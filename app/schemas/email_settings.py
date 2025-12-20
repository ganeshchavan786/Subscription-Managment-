from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class EmailSettingsBase(BaseModel):
    provider: str = "custom"
    smtp_host: str
    smtp_port: int
    smtp_username: str
    smtp_password: str  # Will be encrypted when saving
    smtp_from_email: EmailStr
    smtp_from_name: str = "Subscription SaaS"
    smtp_use_tls: bool = True
    is_active: bool = True

class EmailSettingsCreate(EmailSettingsBase):
    pass

class EmailSettingsUpdate(BaseModel):
    provider: Optional[str] = None
    smtp_host: Optional[str] = None
    smtp_port: Optional[int] = None
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None
    smtp_from_email: Optional[EmailStr] = None
    smtp_from_name: Optional[str] = None
    smtp_use_tls: Optional[bool] = None
    is_active: Optional[bool] = None

class EmailSettingsResponse(BaseModel):
    id: int
    provider: str
    smtp_host: str
    smtp_port: int
    smtp_username: str
    smtp_password: str  # Will be decrypted when reading
    smtp_from_email: str
    smtp_from_name: str
    smtp_use_tls: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

