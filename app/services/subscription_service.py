from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.models.subscription import Subscription
from app.models.product import Product
from app.schemas.subscription import SubscriptionCreate

def calculate_next_billing_date(billing_cycle: str, start_date: datetime) -> datetime:
    """Calculate next billing date based on billing cycle"""
    if billing_cycle == "monthly":
        return start_date + timedelta(days=30)
    elif billing_cycle == "quarterly":
        return start_date + timedelta(days=90)
    elif billing_cycle == "yearly":
        return start_date + timedelta(days=365)
    else:
        return start_date + timedelta(days=30)  # default to monthly

def create_subscription(db: Session, subscription: SubscriptionCreate, product: Product):
    """Create subscription with calculated values"""
    start_date = subscription.start_date or datetime.utcnow()
    amount = subscription.amount or product.price
    next_billing = calculate_next_billing_date(product.billing_cycle, start_date)
    
    db_subscription = Subscription(
        customer_id=subscription.customer_id,
        product_id=subscription.product_id,
        status=subscription.status,
        start_date=start_date,
        end_date=subscription.end_date,
        next_billing_date=next_billing,
        amount=amount
    )
    
    db.add(db_subscription)
    db.commit()
    db.refresh(db_subscription)
    return db_subscription

