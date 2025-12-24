from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    price = Column(Float, nullable=False)
    billing_cycle = Column(String(20), nullable=False)  # monthly, quarterly, yearly
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # High Priority Fields
    product_code = Column(String(50), nullable=True, unique=True, index=True)  # SKU
    category = Column(String(50), nullable=True)
    product_type = Column(String(30), nullable=True, default='Subscription')  # Subscription, One-Time, Add-on, Trial, Free
    trial_period_days = Column(Integer, nullable=True, default=0)
    setup_fee = Column(Float, nullable=True, default=0.0)
    currency = Column(String(3), nullable=True, default='INR')
    tax_rate = Column(Float, nullable=True, default=0.0)  # GST rate percentage
    min_subscription_period = Column(Integer, nullable=True, default=1)  # months
    max_subscription_period = Column(Integer, nullable=True)  # months
    auto_renewal = Column(Boolean, nullable=True, default=True)
    
    # User/Seat Management Fields
    max_users = Column(Integer, nullable=True)  # Maximum users/seats allowed (null = unlimited)
    pricing_model = Column(String(20), nullable=True, default='fixed')  # fixed, per_user, tiered
    price_per_user = Column(Float, nullable=True)  # Price per additional user (for per_user model)
    base_users = Column(Integer, nullable=True, default=1)  # Base number of users included in fixed price

    # Relationships
    subscriptions = relationship("Subscription", back_populates="product", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Product(id={self.id}, name='{self.name}', price={self.price})>"

