from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Optional
from .customer import CustomerResponse
from .product import ProductResponse

class SubscriptionBase(BaseModel):
    customer_id: int
    product_id: int
    status: str = "active"
    start_date: datetime
    end_date: Optional[datetime] = None
    next_billing_date: Optional[datetime] = None
    amount: float
    # User/Seat Management
    num_users: Optional[int] = 1
    # Billing Details
    billing_cycle: Optional[str] = None
    currency: Optional[str] = 'INR'
    tax_rate: Optional[float] = 0.0
    # Pricing Breakdown
    base_amount: Optional[float] = None
    user_amount: Optional[float] = 0.0
    tax_amount: Optional[float] = 0.0
    setup_fee: Optional[float] = 0.0
    # Subscription Management
    cancellation_date: Optional[datetime] = None
    cancellation_reason: Optional[str] = None
    renewal_count: Optional[int] = 0
    last_renewal_date: Optional[datetime] = None
    
    @field_validator('status', mode='before')
    @classmethod
    def validate_status(cls, v):
        if v is None or v == '':
            return 'active'  # Default to active
        # Map old 'inactive' status to 'expired' for backward compatibility
        if v == 'inactive':
            return 'expired'
        if v not in ['active', 'cancelled', 'expired', 'suspended', 'pending']:
            raise ValueError('Status must be active, cancelled, expired, suspended, or pending')
        return v
    
    @field_validator('billing_cycle', mode='before')
    @classmethod
    def validate_billing_cycle(cls, v):
        if v is None or v == '':
            return None  # Allow None for backward compatibility
        if v not in ['monthly', 'quarterly', 'semi-annual', 'yearly', 'one-time']:
            raise ValueError('Billing cycle must be monthly, quarterly, semi-annual, yearly, or one-time')
        return v
    
    @field_validator('num_users', mode='before')
    @classmethod
    def validate_num_users(cls, v):
        if v is None:
            return 1  # Default to 1 user
        if v < 1:
            raise ValueError('Number of users must be at least 1')
        return v
    
    @field_validator('tax_rate', mode='before')
    @classmethod
    def validate_tax_rate(cls, v):
        if v is None:
            return 0.0  # Default to 0
        if v < 0 or v > 100:
            raise ValueError('Tax rate must be between 0 and 100')
        return v

class SubscriptionCreate(BaseModel):
    customer_id: int
    product_id: int
    status: str = "active"
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    next_billing_date: Optional[datetime] = None
    amount: Optional[float] = None
    # User/Seat Management
    num_users: Optional[int] = 1
    # Billing Details (optional - will be copied from product if not provided)
    billing_cycle: Optional[str] = None
    currency: Optional[str] = None
    tax_rate: Optional[float] = None
    # Pricing Breakdown (optional - will be calculated if not provided)
    base_amount: Optional[float] = None
    user_amount: Optional[float] = None
    tax_amount: Optional[float] = None
    setup_fee: Optional[float] = None
    # Subscription Management
    cancellation_reason: Optional[str] = None

class SubscriptionUpdate(BaseModel):
    status: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    next_billing_date: Optional[datetime] = None
    amount: Optional[float] = None
    # User/Seat Management
    num_users: Optional[int] = None
    # Billing Details
    billing_cycle: Optional[str] = None
    currency: Optional[str] = None
    tax_rate: Optional[float] = None
    # Pricing Breakdown
    base_amount: Optional[float] = None
    user_amount: Optional[float] = None
    tax_amount: Optional[float] = None
    setup_fee: Optional[float] = None
    # Subscription Management
    cancellation_date: Optional[datetime] = None
    cancellation_reason: Optional[str] = None
    renewal_count: Optional[int] = None
    last_renewal_date: Optional[datetime] = None
    
    @field_validator('status', mode='before')
    @classmethod
    def validate_status(cls, v):
        if v is None or v == '':
            return None  # Allow None for updates
        # Map old 'inactive' status to 'expired' for backward compatibility
        if v == 'inactive':
            return 'expired'
        if v not in ['active', 'cancelled', 'expired', 'suspended', 'pending']:
            raise ValueError('Status must be active, cancelled, expired, suspended, or pending')
        return v
    
    @field_validator('billing_cycle', mode='before')
    @classmethod
    def validate_billing_cycle(cls, v):
        if v is None or v == '':
            return None  # Allow None for updates
        if v not in ['monthly', 'quarterly', 'semi-annual', 'yearly', 'one-time']:
            raise ValueError('Billing cycle must be monthly, quarterly, semi-annual, yearly, or one-time')
        return v
    
    @field_validator('num_users', mode='before')
    @classmethod
    def validate_num_users(cls, v):
        if v is None:
            return None  # Allow None for updates
        if v < 1:
            raise ValueError('Number of users must be at least 1')
        return v
    
    @field_validator('tax_rate', mode='before')
    @classmethod
    def validate_tax_rate(cls, v):
        if v is None:
            return None  # Allow None for updates
        if v < 0 or v > 100:
            raise ValueError('Tax rate must be between 0 and 100')
        return v

class SubscriptionResponse(SubscriptionBase):
    id: int
    created_at: datetime
    updated_at: datetime
    customer: Optional[CustomerResponse] = None
    product: Optional[ProductResponse] = None

    class Config:
        from_attributes = True

