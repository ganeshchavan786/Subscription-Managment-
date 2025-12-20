from pydantic import BaseModel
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

class SubscriptionCreate(BaseModel):
    customer_id: int
    product_id: int
    status: str = "active"
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    next_billing_date: Optional[datetime] = None
    amount: Optional[float] = None

class SubscriptionUpdate(BaseModel):
    status: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    next_billing_date: Optional[datetime] = None
    amount: Optional[float] = None

class SubscriptionResponse(SubscriptionBase):
    id: int
    created_at: datetime
    updated_at: datetime
    customer: Optional[CustomerResponse] = None
    product: Optional[ProductResponse] = None

    class Config:
        from_attributes = True

