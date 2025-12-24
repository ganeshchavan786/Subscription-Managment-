from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    status = Column(String(20), default="active")  # active, cancelled, expired, suspended
    start_date = Column(DateTime, nullable=False, default=datetime.utcnow)
    end_date = Column(DateTime)
    next_billing_date = Column(DateTime)
    amount = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # User/Seat Management
    num_users = Column(Integer, nullable=True, default=1)  # Number of users/seats in this subscription
    
    # Billing Details (stored at subscription level for historical accuracy)
    billing_cycle = Column(String(20), nullable=True)  # monthly, quarterly, semi-annual, yearly
    currency = Column(String(3), nullable=True, default='INR')
    tax_rate = Column(Float, nullable=True, default=0.0)  # Tax rate at time of subscription
    
    # Pricing Breakdown
    base_amount = Column(Float, nullable=True)  # Base price from product
    user_amount = Column(Float, nullable=True, default=0.0)  # Additional amount for users (if per_user pricing)
    tax_amount = Column(Float, nullable=True, default=0.0)  # Calculated tax amount
    setup_fee = Column(Float, nullable=True, default=0.0)  # Setup fee from product
    
    # Subscription Management
    cancellation_date = Column(DateTime, nullable=True)  # When subscription was cancelled
    cancellation_reason = Column(String(255), nullable=True)  # Reason for cancellation
    renewal_count = Column(Integer, nullable=True, default=0)  # Number of times subscription has renewed
    last_renewal_date = Column(DateTime, nullable=True)  # Last renewal date

    # Relationships
    customer = relationship("Customer", back_populates="subscriptions")
    product = relationship("Product", back_populates="subscriptions")

    def __repr__(self):
        return f"<Subscription(id={self.id}, customer_id={self.customer_id}, product_id={self.product_id}, status='{self.status}')>"

