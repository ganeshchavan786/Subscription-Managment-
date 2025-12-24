from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.models.subscription import Subscription
from app.models.product import Product
from app.schemas.subscription import SubscriptionCreate
from typing import Dict, Optional

def calculate_next_billing_date(billing_cycle: str, start_date: datetime) -> datetime:
    """Calculate next billing date based on billing cycle"""
    if billing_cycle == "monthly":
        return start_date + timedelta(days=30)
    elif billing_cycle == "quarterly":
        return start_date + timedelta(days=90)
    elif billing_cycle == "semi-annual" or billing_cycle == "6-monthly":
        return start_date + timedelta(days=180)
    elif billing_cycle == "yearly":
        return start_date + timedelta(days=365)
    else:
        return start_date + timedelta(days=30)  # default to monthly

def calculate_subscription_pricing(
    product: Product, 
    num_users: int = 1
) -> Dict[str, float]:
    """
    Calculate subscription pricing based on product pricing model and user count.
    
    Returns:
        dict with keys: base_amount, user_amount, tax_amount, total_amount
    """
    try:
        # Get base price (handle None values)
        base_amount = float(product.price) if product.price is not None else 0.0
        setup_fee = float(product.setup_fee) if product.setup_fee is not None else 0.0
        tax_rate = float(product.tax_rate) if product.tax_rate is not None else 0.0
        currency = product.currency if product.currency else 'INR'
        
        # Calculate user-based pricing
        user_amount = 0.0
        pricing_model = product.pricing_model if product.pricing_model else 'fixed'
        base_users = int(product.base_users) if product.base_users is not None else 1
        
        if pricing_model == 'per_user':
            # Per-user pricing: base price includes base_users, additional users charged separately
            if num_users > base_users:
                additional_users = num_users - base_users
                price_per_user = float(product.price_per_user) if product.price_per_user is not None else 0.0
                user_amount = additional_users * price_per_user
            # base_amount already includes base_users, so no change needed
        elif pricing_model == 'fixed':
            # Fixed pricing: multiply base price by number of users
            # If 1 user = 13500, then 2 users = 27000 (price * num_users)
            base_amount = base_amount * num_users
            user_amount = 0.0
        # tiered pricing can be added later
        
        # Calculate subtotal (base + user charges)
        subtotal = base_amount + user_amount
        
        # Calculate tax (on base + user amount, before setup fee)
        tax_amount = (subtotal * tax_rate) / 100.0 if tax_rate > 0 else 0.0
        
        # Total amount: Base + User Amount + Tax + Setup Fee
        # Setup fee is included in total for subscription creation
        total_amount = base_amount + user_amount + tax_amount + setup_fee
        
        return {
            'base_amount': round(base_amount, 2),
            'user_amount': round(user_amount, 2),
            'tax_amount': round(tax_amount, 2),
            'total_amount': round(total_amount, 2),
            'setup_fee': round(setup_fee, 2),
            'subtotal': round(subtotal, 2),
            'currency': currency
        }
    except Exception as e:
        # Fallback to simple pricing if calculation fails
        base_amount = float(product.price) if product.price is not None else 0.0
        return {
            'base_amount': round(base_amount, 2),
            'user_amount': 0.0,
            'tax_amount': 0.0,
            'total_amount': round(base_amount, 2),
            'setup_fee': 0.0,
            'subtotal': round(base_amount, 2),
            'currency': 'INR'
        }

def create_subscription(db: Session, subscription: SubscriptionCreate, product: Product):
    """Create subscription with calculated values including pricing breakdown"""
    try:
        start_date = subscription.start_date or datetime.utcnow()
        num_users = subscription.num_users or 1
        
        # Validate user count against product limits
        if product.max_users and num_users > product.max_users:
            raise ValueError(f"Number of users ({num_users}) exceeds product maximum ({product.max_users})")
        
        # Calculate pricing based on product model and user count
        pricing = calculate_subscription_pricing(product, num_users)
        
        # Use provided amount or calculated total
        amount = subscription.amount or pricing['total_amount']
        
        # Get billing cycle from subscription or product
        billing_cycle = subscription.billing_cycle or (product.billing_cycle if product.billing_cycle else 'monthly')
        next_billing = calculate_next_billing_date(billing_cycle, start_date)
        
        # Get currency and tax rate from subscription or product
        currency = subscription.currency or (product.currency if product.currency else 'INR')
        tax_rate = subscription.tax_rate if subscription.tax_rate is not None else (product.tax_rate if product.tax_rate else 0.0)
        
        db_subscription = Subscription(
            customer_id=subscription.customer_id,
            product_id=subscription.product_id,
            status=subscription.status,
            start_date=start_date,
            end_date=subscription.end_date,
            next_billing_date=next_billing,
            amount=amount,
            # User/Seat Management
            num_users=num_users,
            # Billing Details
            billing_cycle=billing_cycle,
            currency=currency,
            tax_rate=tax_rate,
            # Pricing Breakdown
            base_amount=pricing['base_amount'],
            user_amount=pricing['user_amount'],
            tax_amount=pricing['tax_amount'],
            setup_fee=pricing['setup_fee']
        )
        
        db.add(db_subscription)
        db.commit()
        db.refresh(db_subscription)
        return db_subscription
    except ValueError:
        raise  # Re-raise validation errors
    except Exception as e:
        db.rollback()
        raise Exception(f"Error creating subscription: {str(e)}")

