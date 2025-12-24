from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Optional
import re

class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    billing_cycle: str  # monthly, quarterly, semi-annual, yearly
    is_active: bool = True
    # High Priority Fields
    product_code: Optional[str] = None
    category: Optional[str] = None
    product_type: Optional[str] = 'Subscription'  # Subscription, One-Time, Add-on, Trial, Free
    trial_period_days: Optional[int] = 0
    setup_fee: Optional[float] = 0.0
    currency: Optional[str] = 'INR'
    tax_rate: Optional[float] = 0.0  # GST rate percentage
    min_subscription_period: Optional[int] = 1  # months
    max_subscription_period: Optional[int] = None  # months
    auto_renewal: Optional[bool] = True
    # User/Seat Management Fields
    max_users: Optional[int] = None  # Maximum users/seats (null = unlimited)
    pricing_model: Optional[str] = 'fixed'  # fixed, per_user, tiered
    price_per_user: Optional[float] = None  # Price per additional user
    base_users: Optional[int] = 1  # Base users included in fixed price
    
    @field_validator('billing_cycle')
    @classmethod
    def validate_billing_cycle(cls, v):
        if v and v not in ['monthly', 'quarterly', 'yearly', 'one-time']:
            raise ValueError('Billing cycle must be monthly, quarterly, yearly, or one-time')
        return v
    
    @field_validator('product_type', mode='before')
    @classmethod
    def validate_product_type(cls, v):
        if v is None or v == '':
            return 'Subscription'  # Default value
        if v not in ['Subscription', 'One-Time', 'Add-on', 'Trial', 'Free']:
            raise ValueError('Product type must be Subscription, One-Time, Add-on, Trial, or Free')
        return v
    
    @field_validator('currency', mode='before')
    @classmethod
    def validate_currency(cls, v):
        if v is None or v == '':
            return 'INR'  # Default value
        if len(v) != 3:
            raise ValueError('Currency must be 3 characters (e.g., INR, USD)')
        return v.upper()
    
    @field_validator('tax_rate')
    @classmethod
    def validate_tax_rate(cls, v):
        if v is None:
            return 0.0
        if v < 0 or v > 100:
            raise ValueError('Tax rate must be between 0 and 100')
        return v
    
    @field_validator('trial_period_days')
    @classmethod
    def validate_trial_period(cls, v):
        if v is None:
            return 0
        if v < 0:
            raise ValueError('Trial period cannot be negative')
        return v
    
    @field_validator('price', 'setup_fee', 'price_per_user')
    @classmethod
    def validate_price(cls, v):
        if v is None:
            return 0.0
        if v < 0:
            raise ValueError('Price cannot be negative')
        return v
    
    @field_validator('pricing_model', mode='before')
    @classmethod
    def validate_pricing_model(cls, v):
        if v is None or v == '':
            return 'fixed'  # Default value
        if v not in ['fixed', 'per_user', 'tiered']:
            raise ValueError('Pricing model must be fixed, per_user, or tiered')
        return v
    
    @field_validator('max_users', 'base_users')
    @classmethod
    def validate_users(cls, v):
        if v is not None and v < 1:
            raise ValueError('User count must be at least 1')
        return v

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    billing_cycle: Optional[str] = None
    is_active: Optional[bool] = None
    # High Priority Fields
    product_code: Optional[str] = None
    category: Optional[str] = None
    product_type: Optional[str] = None
    trial_period_days: Optional[int] = None
    setup_fee: Optional[float] = None
    currency: Optional[str] = None
    tax_rate: Optional[float] = None
    min_subscription_period: Optional[int] = None
    max_subscription_period: Optional[int] = None
    auto_renewal: Optional[bool] = None
    # User/Seat Management Fields
    max_users: Optional[int] = None
    pricing_model: Optional[str] = None
    price_per_user: Optional[float] = None
    base_users: Optional[int] = None
    
    @field_validator('billing_cycle')
    @classmethod
    def validate_billing_cycle(cls, v):
        if v and v not in ['monthly', 'quarterly', 'yearly', 'one-time']:
            raise ValueError('Billing cycle must be monthly, quarterly, yearly, or one-time')
        return v
    
    @field_validator('product_type')
    @classmethod
    def validate_product_type(cls, v):
        if v and v not in ['Subscription', 'One-Time', 'Add-on', 'Trial', 'Free']:
            raise ValueError('Product type must be Subscription, One-Time, Add-on, Trial, or Free')
        return v
    
    @field_validator('currency')
    @classmethod
    def validate_currency(cls, v):
        if v and len(v) != 3:
            raise ValueError('Currency must be 3 characters (e.g., INR, USD)')
        return v.upper() if v else None
    
    @field_validator('tax_rate')
    @classmethod
    def validate_tax_rate(cls, v):
        if v is not None and (v < 0 or v > 100):
            raise ValueError('Tax rate must be between 0 and 100')
        return v
    
    @field_validator('trial_period_days')
    @classmethod
    def validate_trial_period(cls, v):
        if v is not None and v < 0:
            raise ValueError('Trial period cannot be negative')
        return v
    
    @field_validator('price', 'setup_fee', 'price_per_user')
    @classmethod
    def validate_price(cls, v):
        if v is not None and v < 0:
            raise ValueError('Price cannot be negative')
        return v
    
    @field_validator('pricing_model')
    @classmethod
    def validate_pricing_model(cls, v):
        if v and v not in ['fixed', 'per_user', 'tiered']:
            raise ValueError('Pricing model must be fixed, per_user, or tiered')
        return v
    
    @field_validator('max_users', 'base_users')
    @classmethod
    def validate_users(cls, v):
        if v is not None and v < 1:
            raise ValueError('User count must be at least 1')
        return v

class ProductResponse(ProductBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

