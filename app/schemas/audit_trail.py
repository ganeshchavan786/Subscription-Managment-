"""
Audit Trail Pydantic Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class AuditTrailBase(BaseModel):
    user_id: Optional[int] = None
    user_email: Optional[str] = None
    action: str
    resource_type: str
    resource_id: Optional[int] = None
    old_values: Optional[Dict[str, Any]] = None
    new_values: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    status: str = "SUCCESS"
    message: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


class AuditTrailCreate(AuditTrailBase):
    pass


class AuditTrailResponse(AuditTrailBase):
    id: int
    timestamp: datetime
    
    class Config:
        from_attributes = True


class AuditTrailFilter(BaseModel):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    user_id: Optional[int] = None
    user_email: Optional[str] = None
    action: Optional[str] = None
    resource_type: Optional[str] = None
    resource_id: Optional[int] = None
    status: Optional[str] = None
    search: Optional[str] = None  # Search in message and details
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)

