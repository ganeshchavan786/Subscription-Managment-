"""
Permission management controller
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import List, Dict
from app.database import get_db
from app.models.user import User
from app.models.permission import Permission
from app.schemas.permission import (
    PermissionResponse,
    RolePermissionsResponse,
    BulkPermissionUpdate
)
from app.utils.permissions import require_admin
from app.services.permission_service import (
    get_role_permissions,
    get_all_permissions,
    bulk_update_permissions,
    check_permission
)
from app.services.log_service import create_log
from app.utils.request_utils import get_client_ip

router = APIRouter(prefix="/api/permissions", tags=["permissions"])

@router.get("/", response_model=Dict[str, List[PermissionResponse]])
def get_all_permissions_endpoint(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get all permissions grouped by role (Admin only)"""
    permissions = get_all_permissions(db)
    result = {}
    for role, perms in permissions.items():
        result[role] = [PermissionResponse.model_validate(p) for p in perms]
    return result

@router.get("/role/{role}", response_model=RolePermissionsResponse)
def get_role_permissions_endpoint(
    role: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get all permissions for a specific role (Admin only)"""
    permissions = get_role_permissions(db, role)
    return RolePermissionsResponse(
        role=role,
        permissions=[PermissionResponse.model_validate(p) for p in permissions]
    )

@router.post("/bulk-update", response_model=Dict[str, str])
def bulk_update_permissions_endpoint(
    update_data: BulkPermissionUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Bulk update permissions for a role (Admin only)"""
    ip_address = get_client_ip(request)
    
    try:
        # Validate input
        if not update_data.role:
            raise ValueError("Role is required")
        
        if not update_data.permissions or len(update_data.permissions) == 0:
            raise ValueError("At least one permission is required")
        
        # Validate each permission
        for perm in update_data.permissions:
            if not isinstance(perm, dict):
                raise ValueError(f"Invalid permission format: {perm}")
            if "resource" not in perm or "action" not in perm or "allowed" not in perm:
                raise ValueError(f"Permission missing required fields: {perm}")
        
        bulk_update_permissions(
            db=db,
            role=update_data.role,
            permissions=update_data.permissions
        )
        
        user_agent = get_user_agent(request)
        
        # Log permission update
        try:
            create_log(
                db=db,
                level="INFO",
                category="Admin",
                action="Permissions Updated",
                message=f"Admin {current_user.email} updated permissions for role: {update_data.role}",
                user_id=current_user.id,
                user_email=current_user.email,
                ip_address=ip_address,
                status="Success",
                details={
                    "role": update_data.role,
                    "permissions_count": len(update_data.permissions)
                }
            )
            
            # Audit trail logging
            log_custom_event(
                db=db,
                user_id=current_user.id,
                user_email=current_user.email,
                action="UPDATE",
                resource_type="Permission",
                resource_id=None,
                message=f"Permissions updated for role: {update_data.role}",
                ip_address=ip_address,
                user_agent=user_agent,
                details={
                    "role": update_data.role,
                    "permissions_count": len(update_data.permissions),
                    "permissions": update_data.permissions
                }
            )
        except Exception as log_error:
            # Don't fail the request if logging fails
            print(f"Failed to log permission update: {log_error}")
        
        return {"message": f"Permissions updated successfully for role: {update_data.role}"}
    except ValueError as ve:
        # Validation errors - return 400
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Validation error: {str(ve)}"
        )
    except Exception as e:
        # Log error
        try:
            create_log(
                db=db,
                level="ERROR",
                category="Admin",
                action="Permissions Update Failed",
                message=f"Failed to update permissions for role {update_data.role}: {str(e)}",
                user_id=current_user.id,
                user_email=current_user.email,
                ip_address=ip_address,
                status="Failed",
                details={"error": str(e), "role": update_data.role if update_data else "unknown"}
            )
        except:
            pass  # Don't fail if logging fails
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update permissions: {str(e)}"
        )

@router.get("/check/{role}/{resource}/{action}", response_model=Dict[str, bool])
def check_permission_endpoint(
    role: str,
    resource: str,
    action: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Check if a role has permission for a resource-action (Admin only)"""
    allowed = check_permission(db, role, resource, action)
    return {"allowed": allowed}

