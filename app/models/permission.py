"""
Permission model for dynamic role-based access control
"""
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base

class Permission(Base):
    __tablename__ = "permissions"
    
    id = Column(Integer, primary_key=True, index=True)
    role = Column(String(20), nullable=False, index=True)  # admin, staff, customer
    resource = Column(String(100), nullable=False)  # e.g., "customers", "products", "subscriptions", "reports", "admin"
    action = Column(String(50), nullable=False)  # e.g., "view", "create", "update", "delete", "import"
    allowed = Column(Boolean, default=True)
    
    # Unique constraint: one permission per role-resource-action combination
    __table_args__ = (
        UniqueConstraint('role', 'resource', 'action', name='unique_role_resource_action'),
    )
    
    def __repr__(self):
        return f"<Permission(role='{self.role}', resource='{self.resource}', action='{self.action}', allowed={self.allowed})>"

