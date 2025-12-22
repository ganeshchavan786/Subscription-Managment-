"""
Permission utilities for role-based access control
"""
from fastapi import Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import Optional, List
from app.database import get_db
from app.models.user import User
from app.controllers.auth_controller import oauth2_scheme
from app.services.auth_service import verify_token, get_user_by_email
from app.services.log_service import create_log
from app.utils.request_utils import get_client_ip
import logging

logger = logging.getLogger(__name__)

def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """Get current authenticated user - checks both Authorization header and cookies"""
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
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    return user

def get_current_user_optional_from_request(request: Request, db: Session) -> Optional[User]:
    """Get current user from request (optional, for HTML pages)"""
    token = request.cookies.get("access_token")
    if not token:
        return None
    
    return get_current_user_from_token(token, db)

def get_current_user_from_token(token: str, db: Session) -> Optional[User]:
    """Get current user from token string"""
    payload = verify_token(token)
    if not payload:
        return None
    
    email = payload.get("sub")
    if not email:
        return None
    
    user = get_user_by_email(db, email)
    if not user or not user.is_active:
        return None
    
    return user

def require_role(allowed_roles: List[str], request: Request = None):
    """Require user to have one of the allowed roles"""
    def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            # Log unauthorized access attempt
            if request:
                ip_address = get_client_ip(request)
                create_log(
                    db=current_user.__dict__.get('_sa_instance_state').session,
                    level="WARNING",
                    category="Security",
                    action="Unauthorized Access Attempt",
                    message=f"User {current_user.email} (Role: {current_user.role}) attempted to access resource requiring roles: {allowed_roles}",
                    user_id=current_user.id,
                    user_email=current_user.email,
                    ip_address=ip_address,
                    status="Failed",
                    details={"user_role": current_user.role, "required_roles": allowed_roles}
                )
            
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {', '.join(allowed_roles)}"
            )
        return current_user
    return role_checker

def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Require admin role"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user

def require_admin_or_staff(current_user: User = Depends(get_current_user)) -> User:
    """Require admin or staff role"""
    if current_user.role not in ["admin", "staff"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin or Staff access required"
        )
    return current_user

def check_dynamic_permission(
    db: Session,
    user: User,
    resource: str,
    action: str
) -> bool:
    """Check permission dynamically from database"""
    from app.services.permission_service import check_permission
    return check_permission(db, user.role, resource, action)

def require_permission(resource: str, action: str):
    """Require specific permission for a resource-action"""
    def permission_checker(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        allowed = check_dynamic_permission(db, current_user, resource, action)
        if not allowed:
            # Log unauthorized access attempt
            ip_address = None  # Would need request object
            create_log(
                db=db,
                level="WARNING",
                category="Security",
                action="Unauthorized Access Attempt",
                message=f"User {current_user.email} (Role: {current_user.role}) attempted to access {resource}.{action} without permission",
                user_id=current_user.id,
                user_email=current_user.email,
                status="Failed",
                details={"resource": resource, "action": action, "user_role": current_user.role}
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {resource}.{action}"
            )
        return current_user
    return permission_checker

def require_admin_or_staff_or_owner(owner_id: int, current_user: User = Depends(get_current_user)) -> User:
    """Require admin, staff, or be the owner"""
    if current_user.role in ["admin", "staff"]:
        return current_user
    
    if current_user.id == owner_id:
        return current_user
    
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Access denied"
    )

def log_permission_check(
    db: Session,
    user: User,
    action: str,
    resource: str,
    allowed: bool,
    request: Request = None,
    details: dict = None
):
    """Log permission check"""
    ip_address = get_client_ip(request) if request else None
    
    create_log(
        db=db,
        level="INFO" if allowed else "WARNING",
        category="Security",
        action=action,
        message=f"Permission check: User {user.email} (Role: {user.role}) {'allowed' if allowed else 'denied'} access to {resource}",
        user_id=user.id,
        user_email=user.email,
        ip_address=ip_address,
        status="Success" if allowed else "Failed",
        details={
            "resource": resource,
            "user_role": user.role,
            **(details or {})
        }
    )

