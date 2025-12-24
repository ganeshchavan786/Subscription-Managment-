from pydantic import BaseModel, EmailStr, field_validator
from datetime import datetime
from typing import Optional
import re

class CustomerBase(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    address: Optional[str] = None
    is_active: bool = True
    # High Priority Fields
    company_name: Optional[str] = None
    contact_person: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    customer_type: Optional[str] = 'Individual'  # B2B, B2C, Individual
    gst_number: Optional[str] = None
    alternate_email: Optional[str] = None  # Changed from EmailStr to avoid validation issues with None
    alternate_phone: Optional[str] = None
    customer_tier: Optional[str] = 'Standard'  # Premium, Standard, Basic, Enterprise
    
    @field_validator('gst_number')
    @classmethod
    def validate_gst_number(cls, v):
        if v is None:
            return None
        if isinstance(v, str) and v.strip():
            # GST format: 15 chars (2 state + 10 PAN + 1 check + 1 Z + 1 A)
            if not re.match(r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$', v.upper()):
                raise ValueError('Invalid GST number format. Expected: 15 characters (e.g., 27AABCU9603R1ZX)')
            return v.upper()
        return None
    
    @field_validator('customer_type', mode='before')
    @classmethod
    def validate_customer_type(cls, v):
        if v is None or v == '':
            return 'Individual'  # Default value
        if v not in ['B2B', 'B2C', 'Individual']:
            raise ValueError('Customer type must be B2B, B2C, or Individual')
        return v
    
    @field_validator('customer_tier', mode='before')
    @classmethod
    def validate_customer_tier(cls, v):
        if v is None or v == '':
            return 'Standard'  # Default value
        if v not in ['Premium', 'Standard', 'Basic', 'Enterprise']:
            raise ValueError('Customer tier must be Premium, Standard, Basic, or Enterprise')
        return v

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    is_active: Optional[bool] = None
    # High Priority Fields
    company_name: Optional[str] = None
    contact_person: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    customer_type: Optional[str] = None
    gst_number: Optional[str] = None
    alternate_email: Optional[str] = None  # Changed from EmailStr to avoid validation issues with None
    alternate_phone: Optional[str] = None
    customer_tier: Optional[str] = None
    
    @field_validator('gst_number')
    @classmethod
    def validate_gst_number(cls, v):
        if v is None:
            return None
        if isinstance(v, str) and v.strip():
            if not re.match(r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$', v.upper()):
                raise ValueError('Invalid GST number format. Expected: 15 characters (e.g., 27AABCU9603R1ZX)')
            return v.upper()
        return None
    
    @field_validator('customer_type')
    @classmethod
    def validate_customer_type(cls, v):
        if v is None:
            return None  # Allow None in updates
        if v not in ['B2B', 'B2C', 'Individual']:
            raise ValueError('Customer type must be B2B, B2C, or Individual')
        return v
    
    @field_validator('customer_tier')
    @classmethod
    def validate_customer_tier(cls, v):
        if v is None:
            return None  # Allow None in updates
        if v not in ['Premium', 'Standard', 'Basic', 'Enterprise']:
            raise ValueError('Customer tier must be Premium, Standard, Basic, or Enterprise')
        return v

class CustomerResponse(CustomerBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

