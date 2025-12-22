"""
Permission service for managing dynamic permissions
"""
from sqlalchemy.orm import Session
from typing import List, Dict, Optional
from app.models.permission import Permission

def get_permission(
    db: Session,
    role: str,
    resource: str,
    action: str
) -> Optional[Permission]:
    """Get a specific permission"""
    return db.query(Permission).filter(
        Permission.role == role,
        Permission.resource == resource,
        Permission.action == action
    ).first()

def check_permission(
    db: Session,
    role: str,
    resource: str,
    action: str
) -> bool:
    """Check if a role has permission for a resource-action"""
    permission = get_permission(db, role, resource, action)
    if permission is None:
        # Default: deny if permission not found
        return False
    return permission.allowed

def get_role_permissions(db: Session, role: str) -> List[Permission]:
    """Get all permissions for a role"""
    return db.query(Permission).filter(Permission.role == role).all()

def get_all_permissions(db: Session) -> Dict[str, List[Permission]]:
    """Get all permissions grouped by role"""
    permissions = db.query(Permission).all()
    result = {}
    for perm in permissions:
        if perm.role not in result:
            result[perm.role] = []
        result[perm.role].append(perm)
    return result

def create_or_update_permission(
    db: Session,
    role: str,
    resource: str,
    action: str,
    allowed: bool
) -> Permission:
    """Create or update a permission"""
    permission = get_permission(db, role, resource, action)
    if permission:
        permission.allowed = allowed
    else:
        permission = Permission(
            role=role,
            resource=resource,
            action=action,
            allowed=allowed
        )
        db.add(permission)
    
    return permission

def bulk_update_permissions(
    db: Session,
    role: str,
    permissions: List[dict]
) -> List[Permission]:
    """Bulk update permissions for a role"""
    updated = []
    try:
        for perm_data in permissions:
            # Validate required fields
            if "resource" not in perm_data or "action" not in perm_data or "allowed" not in perm_data:
                raise ValueError(f"Invalid permission data: {perm_data}")
            
            permission = create_or_update_permission(
                db=db,
                role=role,
                resource=perm_data["resource"],
                action=perm_data["action"],
                allowed=bool(perm_data["allowed"])
            )
            updated.append(permission)
        
        # Commit all changes at once
        db.commit()
        
        # Refresh all permissions
        for permission in updated:
            db.refresh(permission)
        
        return updated
    except Exception as e:
        db.rollback()
        raise e

def initialize_default_permissions(db: Session):
    """Initialize default permissions for all roles - Manual system"""
    default_permissions = [
        # Admin - Full access
        {"role": "admin", "resource": "customers", "action": "view", "allowed": True},
        {"role": "admin", "resource": "customers", "action": "create", "allowed": True},
        {"role": "admin", "resource": "customers", "action": "update", "allowed": True},
        {"role": "admin", "resource": "customers", "action": "delete", "allowed": True},
        {"role": "admin", "resource": "customers", "action": "import", "allowed": True},
        
        {"role": "admin", "resource": "products", "action": "view", "allowed": True},
        {"role": "admin", "resource": "products", "action": "create", "allowed": True},
        {"role": "admin", "resource": "products", "action": "update", "allowed": True},
        {"role": "admin", "resource": "products", "action": "delete", "allowed": True},
        {"role": "admin", "resource": "products", "action": "import", "allowed": True},
        
        {"role": "admin", "resource": "subscriptions", "action": "view", "allowed": True},
        {"role": "admin", "resource": "subscriptions", "action": "create", "allowed": True},
        {"role": "admin", "resource": "subscriptions", "action": "update", "allowed": True},
        {"role": "admin", "resource": "subscriptions", "action": "delete", "allowed": True},
        {"role": "admin", "resource": "subscriptions", "action": "import", "allowed": True},
        
        {"role": "admin", "resource": "reports", "action": "view", "allowed": True},
        {"role": "admin", "resource": "reports", "action": "create", "allowed": True},
        {"role": "admin", "resource": "reports", "action": "export", "allowed": True},
        {"role": "admin", "resource": "reports", "action": "delete", "allowed": True},
        
        {"role": "admin", "resource": "admin", "action": "view", "allowed": True},
        {"role": "admin", "resource": "admin", "action": "manage", "allowed": True},
        
        {"role": "admin", "resource": "users", "action": "view", "allowed": True},
        {"role": "admin", "resource": "users", "action": "create", "allowed": True},
        {"role": "admin", "resource": "users", "action": "update", "allowed": True},
        {"role": "admin", "resource": "users", "action": "delete", "allowed": True},
        
        {"role": "admin", "resource": "permissions", "action": "manage", "allowed": True},
        
        # Staff - Limited access
        {"role": "staff", "resource": "customers", "action": "view", "allowed": True},
        {"role": "staff", "resource": "customers", "action": "create", "allowed": True},
        {"role": "staff", "resource": "customers", "action": "update", "allowed": True},
        {"role": "staff", "resource": "customers", "action": "delete", "allowed": True},
        {"role": "staff", "resource": "customers", "action": "import", "allowed": True},
        
        {"role": "staff", "resource": "products", "action": "view", "allowed": True},
        {"role": "staff", "resource": "products", "action": "create", "allowed": True},
        {"role": "staff", "resource": "products", "action": "update", "allowed": True},
        {"role": "staff", "resource": "products", "action": "delete", "allowed": True},
        {"role": "staff", "resource": "products", "action": "import", "allowed": True},
        
        {"role": "staff", "resource": "subscriptions", "action": "view", "allowed": True},
        {"role": "staff", "resource": "subscriptions", "action": "create", "allowed": True},
        {"role": "staff", "resource": "subscriptions", "action": "update", "allowed": True},
        {"role": "staff", "resource": "subscriptions", "action": "delete", "allowed": True},
        {"role": "staff", "resource": "subscriptions", "action": "import", "allowed": True},
        
        {"role": "staff", "resource": "reports", "action": "view", "allowed": True},
        {"role": "staff", "resource": "reports", "action": "create", "allowed": False},
        {"role": "staff", "resource": "reports", "action": "export", "allowed": False},
        {"role": "staff", "resource": "reports", "action": "delete", "allowed": False},
        
        {"role": "staff", "resource": "admin", "action": "view", "allowed": False},
        {"role": "staff", "resource": "admin", "action": "manage", "allowed": False},
        
        {"role": "staff", "resource": "users", "action": "view", "allowed": False},
        {"role": "staff", "resource": "users", "action": "create", "allowed": False},
        {"role": "staff", "resource": "users", "action": "update", "allowed": False},
        {"role": "staff", "resource": "users", "action": "delete", "allowed": False},
        
        # Customer - Minimal access
        {"role": "customer", "resource": "customers", "action": "view", "allowed": False},
        {"role": "customer", "resource": "customers", "action": "create", "allowed": False},
        {"role": "customer", "resource": "customers", "action": "update", "allowed": False},
        {"role": "customer", "resource": "customers", "action": "delete", "allowed": False},
        
        {"role": "customer", "resource": "products", "action": "view", "allowed": False},
        {"role": "customer", "resource": "products", "action": "create", "allowed": False},
        
        {"role": "customer", "resource": "subscriptions", "action": "view", "allowed": True},  # Own only
        {"role": "customer", "resource": "subscriptions", "action": "create", "allowed": False},
        {"role": "customer", "resource": "subscriptions", "action": "update", "allowed": False},
        {"role": "customer", "resource": "subscriptions", "action": "delete", "allowed": False},
        
        {"role": "customer", "resource": "reports", "action": "view", "allowed": False},
        
        {"role": "customer", "resource": "admin", "action": "view", "allowed": False},
        {"role": "customer", "resource": "users", "action": "view", "allowed": False},
    ]
    
    for perm_data in default_permissions:
        create_or_update_permission(
            db=db,
            role=perm_data["role"],
            resource=perm_data["resource"],
            action=perm_data["action"],
            allowed=perm_data["allowed"]
        )

