"""
Report schemas for API validation
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ReportBase(BaseModel):
    name: str
    display_name: str
    description: Optional[str] = None
    category: Optional[str] = None
    url: str
    icon: Optional[str] = None
    is_active: bool = True
    sort_order: int = 0

class ReportCreate(ReportBase):
    pass

class ReportUpdate(BaseModel):
    display_name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    url: Optional[str] = None
    icon: Optional[str] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None

class ReportResponse(ReportBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class ReportAssignmentBase(BaseModel):
    report_id: int
    role: str
    is_assigned: bool = True

class ReportAssignmentCreate(ReportAssignmentBase):
    pass

class ReportAssignmentUpdate(BaseModel):
    is_assigned: Optional[bool] = None

class ReportAssignmentResponse(ReportAssignmentBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class ReportWithAssignments(ReportResponse):
    assignments: List[ReportAssignmentResponse] = []

class BulkReportAssignment(BaseModel):
    report_id: int
    roles: List[str]  # List of roles to assign

class BulkReportAssignmentUpdate(BaseModel):
    assignments: List[BulkReportAssignment]  # Multiple reports at once

