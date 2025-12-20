"""
Log Schemas for API
"""
from pydantic import BaseModel
from typing import Optional, Dict
from datetime import datetime


class LogCreate(BaseModel):
    level: str
    category: str
    action: str
    message: str
    user_id: Optional[int] = None
    user_email: Optional[str] = None
    ip_address: Optional[str] = None
    details: Optional[Dict] = None
    status: str = "Success"


class LogResponse(BaseModel):
    id: int
    timestamp: datetime
    level: str
    category: str
    action: str
    user_id: Optional[int]
    user_email: Optional[str]
    ip_address: Optional[str]
    details: Optional[Dict]
    status: str
    message: str

    class Config:
        from_attributes = True


class LogFilter(BaseModel):
    level: Optional[str] = None
    category: Optional[str] = None
    user_id: Optional[int] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    search: Optional[str] = None
    skip: int = 0
    limit: int = 100

