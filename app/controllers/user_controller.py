from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.user import User
from app.models.customer import Customer
from app.services.job_queue_service import enqueue_email_task
import logging

logger = logging.getLogger(__name__)
from app.schemas.user import UserCreate, UserUpdate, UserResponse, PasswordChange
from app.services.auth_service import create_user, get_user_by_email
from app.services.password_service import verify_password, hash_password, is_password_strong
from app.controllers.auth_controller import oauth2_scheme
from app.services.auth_service import verify_token as verify_auth_token
from app.services.log_service import create_log
from app.services.audit_service import log_create, log_update
from app.utils.request_utils import get_client_ip, get_user_agent
from fastapi import Request
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/users", tags=["users"])

def get_current_user_role(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    """Get current user and verify authentication"""
    payload = verify_auth_token(token)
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

def require_admin(current_user: User = Depends(get_current_user_role)):
    """Require admin role"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user

@router.get("/", response_model=List[UserResponse])
def get_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get all users (admin only)"""
    users = db.query(User).offset(skip).limit(limit).all()
    return users

@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_role)
):
    """Get user by ID"""
    # Users can only see their own profile unless admin
    if current_user.role != "admin" and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this user"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.post("/", response_model=UserResponse)
def create_user_endpoint(
    user_data: UserCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create new user (admin only)"""
    ip_address = get_client_ip(request)
    
    # Check if email exists
    existing = get_user_by_email(db, user_data.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Validate password
    if user_data.password != user_data.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")
    
    is_strong, message = is_password_strong(user_data.password)
    if not is_strong:
        raise HTTPException(status_code=400, detail=message)
    
    # Validate customer if provided
    if user_data.customer_id:
        customer = db.query(Customer).filter(Customer.id == user_data.customer_id).first()
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
    
    user = create_user(
        db=db,
        email=user_data.email,
        password=user_data.password,
        full_name=user_data.full_name,
        role=user_data.role,
        customer_id=user_data.customer_id
    )
    
    user_agent = get_user_agent(request)
    
    # Log user creation by admin
    create_log(
        db=db,
        level="INFO",
        category="Admin",
        action="User Created",
        message=f"Admin {current_user.email} created new user: {user_data.email} (Role: {user_data.role})",
        user_id=current_user.id,
        user_email=current_user.email,
        ip_address=ip_address,
        status="Success",
        details={"created_user_id": user.id, "created_user_email": user.email, "role": user_data.role}
    )
    
    # Audit trail logging
    log_create(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        resource_type="User",
        resource_id=user.id,
        new_values={
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "customer_id": user.customer_id,
            "is_active": user.is_active
        },
        ip_address=ip_address,
        user_agent=user_agent,
        message=f"User '{user.email}' created by admin"
    )
    
    # Queue welcome email in background
    try:
        # Get customer if linked
        customer = None
        if user.customer_id:
            customer = db.query(Customer).filter(Customer.id == user.customer_id).first()
        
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
            # If no customer, still try to send welcome email with user info
            # We'll need to handle this in the email task
            logger.info(f"No customer linked, skipping welcome email for {user.email}")
    except Exception as e:
        logger.error(f"Failed to queue welcome email: {str(e)}")
        # Don't fail user creation if email queueing fails
    
    return user

@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_role)
):
    """Update user"""
    ip_address = get_client_ip(request)
    
    # Users can only update their own profile unless admin
    if current_user.role != "admin" and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this user"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    old_role = user.role
    
    # Store old values for audit trail
    old_values = {
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "customer_id": user.customer_id,
        "is_active": user.is_active
    }
    
    # Admin can change role, others cannot
    if current_user.role != "admin" and "role" in user_data.dict(exclude_unset=True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot change role"
        )
    
    update_data = user_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    
    user_agent = get_user_agent(request)
    
    # Log user update
    if 'role' in update_data and old_role != user.role:
        create_log(
            db=db,
            level="INFO",
            category="Admin",
            action="User Role Changed",
            message=f"Admin {current_user.email} changed role of {user.email}: {old_role} → {user.role}",
            user_id=current_user.id,
            user_email=current_user.email,
            ip_address=ip_address,
            status="Success",
            details={"target_user_id": user_id, "old_role": old_role, "new_role": user.role}
        )
    else:
        create_log(
            db=db,
            level="INFO",
            category="User Activity",
            action="User Updated",
            message=f"User updated: {user.email}",
            user_id=current_user.id,
            user_email=current_user.email,
            ip_address=ip_address,
            status="Success",
            details={"target_user_id": user_id, "updated_fields": list(update_data.keys())}
        )
    
    # Audit trail logging
    log_update(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        resource_type="User",
        resource_id=user_id,
        old_values=old_values,
        new_values={**old_values, **update_data},
        ip_address=ip_address,
        user_agent=user_agent,
        message=f"User '{user.email}' updated"
    )
    
    return user

@router.post("/{user_id}/change-password")
def change_password(
    user_id: int,
    password_data: PasswordChange,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_role)
):
    """Change user password"""
    # Users can only change their own password unless admin
    if current_user.role != "admin" and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Verify current password (unless admin)
    if current_user.role != "admin":
        if not verify_password(password_data.current_password, user.password_hash):
            raise HTTPException(status_code=400, detail="Current password is incorrect")
    
    # Validate new password
    if password_data.new_password != password_data.confirm_password:
        raise HTTPException(status_code=400, detail="New passwords do not match")
    
    is_strong, message = is_password_strong(password_data.new_password)
    if not is_strong:
        raise HTTPException(status_code=400, detail=message)
    
    # Update password
    user.password_hash = hash_password(password_data.new_password)
    db.commit()
    
    return {"message": "Password changed successfully"}

@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete user (admin only)"""
    ip_address = get_client_ip(request)
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")
    
    user_email = user.email
    user_role = user.role
    db.delete(user)
    db.commit()
    
    # Log user deletion
    create_log(
        db=db,
        level="INFO",
        category="Admin",
        action="User Deleted",
        message=f"Admin {current_user.email} deleted user: {user_email} (Role: {user_role})",
        user_id=current_user.id,
        user_email=current_user.email,
        ip_address=ip_address,
        status="Success",
        details={"deleted_user_id": user_id, "deleted_user_email": user_email}
    )
    
    return {"message": "User deleted successfully"}

