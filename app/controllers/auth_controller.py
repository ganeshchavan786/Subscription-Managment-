from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from app.database import get_db
from app.models.user import User
from app.models.customer import Customer
from app.schemas.user import LoginRequest, LoginResponse, UserCreate, UserResponse
from app.services.auth_service import (
    authenticate_user,
    create_access_token,
    create_user,
    get_user_by_email,
    ACCESS_TOKEN_EXPIRE_HOURS
)
from app.services.password_service import is_password_strong
from app.services.log_service import create_log
from app.utils.request_utils import get_client_ip
from app.services.job_queue_service import enqueue_email_task
from fastapi import Request
from app.middleware.rate_limit import limiter, RATE_LIMITS
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/auth", tags=["authentication"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

@router.post("/register", response_model=UserResponse)
@limiter.limit(RATE_LIMITS["register"])
def register(user_data: UserCreate, request: Request, db: Session = Depends(get_db)):
    """Register new user"""
    ip_address = get_client_ip(request)
    
    # Check if email already exists
    existing_user = get_user_by_email(db, user_data.email)
    if existing_user:
        create_log(
            db=db,
            level="WARNING",
            category="Auth",
            action="Registration Failed",
            message=f"Registration attempt with existing email: {user_data.email}",
            ip_address=ip_address,
            status="Failed",
            details={"reason": "Email already registered"}
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Validate password
    if user_data.password != user_data.confirm_password:
        create_log(
            db=db,
            level="WARNING",
            category="Auth",
            action="Registration Failed",
            message=f"Registration attempt with password mismatch: {user_data.email}",
            ip_address=ip_address,
            status="Failed",
            details={"reason": "Passwords do not match"}
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match"
        )
    
    # Check password strength
    is_strong, message = is_password_strong(user_data.password)
    if not is_strong:
        create_log(
            db=db,
            level="WARNING",
            category="Auth",
            action="Registration Failed",
            message=f"Registration attempt with weak password: {user_data.email}",
            ip_address=ip_address,
            status="Failed",
            details={"reason": message}
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )
    
    # Check if customer exists (if customer_id provided)
    customer_id = None
    if user_data.customer_id:
        customer = db.query(Customer).filter(Customer.id == user_data.customer_id).first()
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        customer_id = user_data.customer_id
    
    # Try to link by email if customer_id not provided
    if not customer_id:
        customer = db.query(Customer).filter(Customer.email == user_data.email).first()
        if customer:
            customer_id = customer.id
    
    # Create user
    try:
        user = create_user(
            db=db,
            email=user_data.email,
            password=user_data.password,
            full_name=user_data.full_name,
            role=user_data.role,
            customer_id=customer_id
        )
        
        # Log successful registration
        create_log(
            db=db,
            level="INFO",
            category="Auth",
            action="Registration Success",
            message=f"New user registered: {user_data.email} (Role: {user_data.role})",
            user_id=user.id,
            user_email=user.email,
            ip_address=ip_address,
            status="Success",
            details={"role": user_data.role, "customer_id": customer_id}
        )
        
        # Queue welcome email in background
        try:
            # Get customer if linked
            customer = None
            if customer_id:
                customer = db.query(Customer).filter(Customer.id == customer_id).first()
            
            # Queue welcome email
            if customer:
                job_id = enqueue_email_task(
                    customer_id=customer.id,
                    email_type='welcome',
                    user_email=user.email,
                    user_name=user.full_name,
                    role=user.role
                )
                logger.info(f"Welcome email queued: job_id={job_id} for customer {customer.id}")
            else:
                # If no customer, still send welcome email with user info
                # We'll need to create a dummy customer or modify the email task
                # For now, skip if no customer
                logger.info(f"No customer linked, skipping welcome email for {user.email}")
        except Exception as e:
            logger.error(f"Failed to queue welcome email: {str(e)}")
            # Don't fail registration if email queueing fails
        
        return user
    except Exception as e:
        logger.error(f"Error creating user: {str(e)}")
        create_log(
            db=db,
            level="ERROR",
            category="Auth",
            action="Registration Error",
            message=f"Error creating user: {user_data.email} - {str(e)}",
            ip_address=ip_address,
            status="Failed",
            details={"error": str(e)}
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error creating user"
        )

@router.post("/login", response_model=LoginResponse)
@limiter.limit(RATE_LIMITS["login"])
def login(login_data: LoginRequest, request: Request, db: Session = Depends(get_db)):
    """Login user"""
    from fastapi.responses import JSONResponse
    
    ip_address = get_client_ip(request)
    
    # Authenticate user
    user = authenticate_user(db, login_data.email, login_data.password)
    if not user:
        # Log failed login attempt
        create_log(
            db=db,
            level="WARNING",
            category="Auth",
            action="Login Failed",
            message=f"Failed login attempt for email: {login_data.email}",
            user_email=login_data.email,
            ip_address=ip_address,
            status="Failed",
            details={"reason": "Incorrect email or password"}
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id, "role": user.role},
        expires_delta=access_token_expires
    )
    
    # Log successful login
    create_log(
        db=db,
        level="INFO",
        category="Auth",
        action="Login Success",
        message=f"User logged in: {user.email} (Role: {user.role})",
        user_id=user.id,
        user_email=user.email,
        ip_address=ip_address,
        status="Success",
        details={"role": user.role}
    )
    
    # Create response with cookie
    login_response = JSONResponse(content={
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "is_active": user.is_active,
            "customer_id": user.customer_id,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "updated_at": user.updated_at.isoformat() if user.updated_at else None,
            "last_login": user.last_login.isoformat() if user.last_login else None
        }
    })
    
    # Set cookie for server-side authentication
    login_response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        max_age=ACCESS_TOKEN_EXPIRE_HOURS * 3600,
        samesite="lax"
    )
    
    return login_response

@router.post("/logout")
def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    """Logout user"""
    from app.services.auth_service import verify_token
    from app.controllers.auth_controller import oauth2_scheme
    
    ip_address = get_client_ip(request)
    
    # Try to get user info from token
    try:
        token = request.cookies.get("access_token") or request.headers.get("Authorization", "").replace("Bearer ", "")
        if token:
            payload = verify_token(token)
            if payload:
                email = payload.get("sub")
                user = get_user_by_email(db, email)
                if user:
                    create_log(
                        db=db,
                        level="INFO",
                        category="Auth",
                        action="Logout",
                        message=f"User logged out: {email}",
                        user_id=user.id,
                        user_email=user.email,
                        ip_address=ip_address,
                        status="Success"
                    )
    except Exception as e:
        logger.error(f"Error logging logout: {str(e)}")
    
    response.delete_cookie(key="access_token")
    return {"message": "Logged out successfully"}

@router.get("/me", response_model=UserResponse)
def get_current_user(request: Request, db: Session = Depends(get_db)):
    """Get current logged in user - checks both Authorization header and cookies"""
    from app.services.auth_service import verify_token
    
    # Try to get token from Authorization header first
    token = None
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header.replace("Bearer ", "")
    
    # If no token in header, try to get from cookie
    if not token:
        token = request.cookies.get("access_token")
    
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    payload = verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
    
    email = payload.get("sub")
    user = get_user_by_email(db, email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    return user

