"""
Permission schemas for API
"""
from pydantic import BaseModel
from typing import List, Optional

class PermissionBase(BaseModel):
    role: str
    resource: str
    action: str
    allowed: bool = True

class PermissionCreate(PermissionBase):
    pass

class PermissionUpdate(BaseModel):
    allowed: bool

class PermissionResponse(PermissionBase):
    id: int
    
    class Config:
        from_attributes = True

class RolePermissionsResponse(BaseModel):
    role: str
    permissions: List[PermissionResponse]

class BulkPermissionUpdate(BaseModel):
    role: str
    permissions: List[dict]  # [{"resource": "customers", "action": "view", "allowed": true}, ...]

