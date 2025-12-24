from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import inspect
from typing import List
from datetime import datetime
import logging
import traceback
from app.database import get_db, engine
from app.models.subscription import Subscription
from app.models.product import Product
from app.models.customer import Customer
from app.schemas.subscription import SubscriptionCreate, SubscriptionUpdate, SubscriptionResponse
from app.schemas.customer import CustomerResponse
from app.schemas.product import ProductResponse
from app.services.subscription_service import create_subscription
from app.services.email_service import (
    send_subscription_created_email,
    send_cancellation_email,
    send_expiration_email
)
from app.services.job_queue_service import enqueue_email_task
from app.services.log_service import create_log
from app.services.audit_service import log_create, log_update, log_delete, log_custom_event
from app.utils.request_utils import get_client_ip, get_user_agent
from app.controllers.auth_controller import oauth2_scheme
from app.services.auth_service import verify_token, get_user_by_email
from app.utils.permissions import require_admin_or_staff, get_current_user
from app.models.user import User

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/subscriptions", tags=["subscriptions"])

@router.get("/", response_model=List[SubscriptionResponse])
def get_subscriptions(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get subscriptions - Admin/Staff see all, Customer sees only own"""
    try:
        # Note: Schema verification disabled - using safe_get_attr for backward compatibility
        # If customer role, filter by customer_id
        if current_user.role == "customer":
            if not current_user.customer_id:
                return []  # Customer without linked customer_id has no subscriptions
            subscriptions = db.query(Subscription).options(
                joinedload(Subscription.customer),
                joinedload(Subscription.product)
            ).filter(
                Subscription.customer_id == current_user.customer_id
            ).offset(skip).limit(limit).all()
        else:
            # Admin and Staff see all subscriptions - use joinedload for efficient loading
            subscriptions = db.query(Subscription).options(
                joinedload(Subscription.customer),
                joinedload(Subscription.product)
            ).offset(skip).limit(limit).all()
        
        # Helper function to safely get attribute with default
        def safe_get_attr(obj, attr_name, default=None):
            try:
                value = getattr(obj, attr_name, default)
                return value if value is not None else default
            except (AttributeError, KeyError):
                return default
        
        # Manually serialize subscriptions to handle None values and missing attributes
        serialized_subscriptions = []
        for sub in subscriptions:
            try:
                # Get customer and product from loaded relationships (already loaded via joinedload)
                customer = sub.customer if hasattr(sub, 'customer') else None
                product = sub.product if hasattr(sub, 'product') else None
                
                # Fallback: Load if not already loaded
                if not customer and sub.customer_id:
                    customer = db.query(Customer).filter(Customer.id == sub.customer_id).first()
                if not product and sub.product_id:
                    product = db.query(Product).filter(Product.id == sub.product_id).first()
                
                # Get billing_cycle from subscription or product
                billing_cycle = safe_get_attr(sub, 'billing_cycle')
                if not billing_cycle and product:
                    billing_cycle = product.billing_cycle
                
                # Get currency from subscription or product
                currency = safe_get_attr(sub, 'currency', 'INR')
                if currency == 'INR' and product and product.currency:
                    currency = product.currency
                
                # Get tax_rate from subscription or product
                tax_rate = float(safe_get_attr(sub, 'tax_rate', 0.0))
                if tax_rate == 0.0 and product and product.tax_rate:
                    tax_rate = float(product.tax_rate)
                
                # Calculate tax_amount if not set but tax_rate is available
                tax_amount = float(safe_get_attr(sub, 'tax_amount', 0.0))
                base_amount = float(safe_get_attr(sub, 'base_amount', 0.0)) if safe_get_attr(sub, 'base_amount') is not None else (float(safe_get_attr(sub, 'amount', 0.0)) if safe_get_attr(sub, 'amount') else 0.0)
                user_amount = float(safe_get_attr(sub, 'user_amount', 0.0))
                setup_fee = float(safe_get_attr(sub, 'setup_fee', 0.0))
                
                # Recalculate tax if tax_amount is 0 but tax_rate > 0
                if tax_amount == 0.0 and tax_rate > 0:
                    subtotal = base_amount + user_amount
                    tax_amount = (subtotal * tax_rate) / 100.0
                
                # Recalculate total amount if needed (Base + User + Tax + Setup)
                amount = float(safe_get_attr(sub, 'amount', 0.0))
                calculated_total = base_amount + user_amount + tax_amount + setup_fee
                if amount == 0.0 or abs(amount - (base_amount + user_amount)) < 0.01:  # If amount doesn't include tax/setup
                    amount = calculated_total
                
                # Prepare customer response
                customer_response = None
                if customer:
                    try:
                        customer_dict = {
                            'id': customer.id,
                            'name': customer.name,
                            'email': customer.email,
                            'phone': getattr(customer, 'phone', None),
                            'address': getattr(customer, 'address', None),
                            'is_active': getattr(customer, 'is_active', True),
                            'company_name': getattr(customer, 'company_name', None),
                            'contact_person': getattr(customer, 'contact_person', None),
                            'city': getattr(customer, 'city', None),
                            'state': getattr(customer, 'state', None),
                            'pincode': getattr(customer, 'pincode', None),
                            'customer_type': getattr(customer, 'customer_type', 'Individual'),
                            'gst_number': getattr(customer, 'gst_number', None),
                            'alternate_email': getattr(customer, 'alternate_email', None),
                            'alternate_phone': getattr(customer, 'alternate_phone', None),
                            'customer_tier': getattr(customer, 'customer_tier', 'Standard'),
                            'created_at': customer.created_at,
                            'updated_at': customer.updated_at
                        }
                        customer_response = CustomerResponse(**customer_dict)
                    except Exception as e:
                        logger.warning(f"Error serializing customer {customer.id}: {e}")
                        logger.warning(traceback.format_exc())
                
                # Prepare product response
                product_response = None
                if product:
                    try:
                        product_dict = {
                            'id': product.id,
                            'name': product.name,
                            'description': getattr(product, 'description', None),
                            'price': float(product.price) if product.price else 0.0,
                            'billing_cycle': product.billing_cycle if product.billing_cycle else 'monthly',
                            'is_active': getattr(product, 'is_active', True),
                            'product_code': getattr(product, 'product_code', None),
                            'category': getattr(product, 'category', None),
                            'product_type': getattr(product, 'product_type', 'Subscription'),
                            'trial_period_days': getattr(product, 'trial_period_days', 0),
                            'setup_fee': float(getattr(product, 'setup_fee', 0.0)) if getattr(product, 'setup_fee', None) else 0.0,
                            'currency': getattr(product, 'currency', 'INR'),
                            'tax_rate': float(getattr(product, 'tax_rate', 0.0)) if getattr(product, 'tax_rate', None) else 0.0,
                            'min_subscription_period': getattr(product, 'min_subscription_period', 1),
                            'max_subscription_period': getattr(product, 'max_subscription_period', None),
                            'auto_renewal': getattr(product, 'auto_renewal', True),
                            'max_users': getattr(product, 'max_users', None),
                            'pricing_model': getattr(product, 'pricing_model', 'fixed'),
                            'price_per_user': float(getattr(product, 'price_per_user', 0.0)) if getattr(product, 'price_per_user', None) else None,
                            'base_users': getattr(product, 'base_users', 1),
                            'created_at': product.created_at,
                            'updated_at': product.updated_at
                        }
                        product_response = ProductResponse(**product_dict)
                    except Exception as e:
                        logger.warning(f"Error serializing product {product.id}: {e}")
                        logger.warning(traceback.format_exc())
                
                sub_dict = {
                    'id': sub.id,
                    'customer_id': sub.customer_id,
                    'product_id': sub.product_id,
                    'status': safe_get_attr(sub, 'status', 'active'),
                    'start_date': sub.start_date,
                    'end_date': safe_get_attr(sub, 'end_date'),
                    'next_billing_date': safe_get_attr(sub, 'next_billing_date'),
                    'amount': amount,
                    'num_users': safe_get_attr(sub, 'num_users', 1),
                    'billing_cycle': billing_cycle,
                    'currency': currency,
                    'tax_rate': tax_rate,
                    'base_amount': base_amount if base_amount > 0 else None,
                    'user_amount': user_amount,
                    'tax_amount': tax_amount,
                    'setup_fee': setup_fee,
                    'cancellation_date': safe_get_attr(sub, 'cancellation_date'),
                    'cancellation_reason': safe_get_attr(sub, 'cancellation_reason'),
                    'renewal_count': safe_get_attr(sub, 'renewal_count', 0),
                    'last_renewal_date': safe_get_attr(sub, 'last_renewal_date'),
                    'created_at': sub.created_at,
                    'updated_at': sub.updated_at,
                    'customer': customer_response,
                    'product': product_response
                }
                
                # Handle 'inactive' status - map to 'expired' for backward compatibility
                if sub_dict.get('status') == 'inactive':
                    sub_dict['status'] = 'expired'
                
                # Create response object with customer and product included
                response_obj = SubscriptionResponse(**sub_dict)
                
                serialized_subscriptions.append(response_obj)
            except Exception as e:
                logger.warning(f"Error serializing subscription {sub.id}: {e}")
                logger.warning(traceback.format_exc())
                # Skip problematic subscriptions but continue processing others
                continue
        
        return serialized_subscriptions
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        error_type = type(e).__name__
        logger.error(f"Error fetching subscriptions: {error_type}: {error_msg}")
        logger.error(traceback.format_exc())
        
        # Provide more specific error message
        if "no such column" in error_msg.lower() or "operationalerror" in error_type.lower():
            detail_msg = f"Database schema error: {error_msg}. Please restart the server to clear SQLAlchemy schema cache."
        elif "validation" in error_msg.lower() or "pydantic" in error_type.lower():
            detail_msg = f"Validation error: {error_msg}. Check subscription data."
        else:
            detail_msg = f"Error fetching subscriptions: {error_msg}"
        
        raise HTTPException(status_code=500, detail=detail_msg)

@router.get("/{subscription_id}", response_model=SubscriptionResponse)
def get_subscription(subscription_id: int, db: Session = Depends(get_db)):
    """Get subscription by ID"""
    try:
        # Load subscription with customer and product relationships
        subscription = db.query(Subscription).options(
            joinedload(Subscription.customer),
            joinedload(Subscription.product)
        ).filter(Subscription.id == subscription_id).first()
        
        if not subscription:
            raise HTTPException(status_code=404, detail="Subscription not found")
        
        # Helper function to safely get attribute with default
        def safe_get_attr(obj, attr_name, default=None):
            try:
                value = getattr(obj, attr_name, default)
                return value if value is not None else default
            except (AttributeError, KeyError):
                return default
        
        # Get customer and product from loaded relationships
        customer = subscription.customer if hasattr(subscription, 'customer') else None
        product = subscription.product if hasattr(subscription, 'product') else None
        
        # Fallback: Load if not already loaded
        if not customer and subscription.customer_id:
            customer = db.query(Customer).filter(Customer.id == subscription.customer_id).first()
        if not product and subscription.product_id:
            product = db.query(Product).filter(Product.id == subscription.product_id).first()
        
        # Prepare customer response
        customer_response = None
        if customer:
            try:
                customer_dict = {
                    'id': customer.id,
                    'name': customer.name,
                    'email': customer.email,
                    'phone': getattr(customer, 'phone', None),
                    'address': getattr(customer, 'address', None),
                    'is_active': getattr(customer, 'is_active', True),
                    'company_name': getattr(customer, 'company_name', None),
                    'contact_person': getattr(customer, 'contact_person', None),
                    'city': getattr(customer, 'city', None),
                    'state': getattr(customer, 'state', None),
                    'pincode': getattr(customer, 'pincode', None),
                    'customer_type': getattr(customer, 'customer_type', 'Individual'),
                    'gst_number': getattr(customer, 'gst_number', None),
                    'alternate_email': getattr(customer, 'alternate_email', None),
                    'alternate_phone': getattr(customer, 'alternate_phone', None),
                    'customer_tier': getattr(customer, 'customer_tier', 'Standard'),
                    'created_at': customer.created_at,
                    'updated_at': customer.updated_at
                }
                customer_response = CustomerResponse(**customer_dict)
            except Exception as e:
                logger.warning(f"Error serializing customer {customer.id}: {e}")
        
        # Prepare product response
        product_response = None
        if product:
            try:
                product_dict = {
                    'id': product.id,
                    'name': product.name,
                    'description': getattr(product, 'description', None),
                    'price': float(product.price) if product.price else 0.0,
                    'billing_cycle': product.billing_cycle if product.billing_cycle else 'monthly',
                    'is_active': getattr(product, 'is_active', True),
                    'product_code': getattr(product, 'product_code', None),
                    'category': getattr(product, 'category', None),
                    'product_type': getattr(product, 'product_type', 'Subscription'),
                    'trial_period_days': getattr(product, 'trial_period_days', 0),
                    'setup_fee': float(getattr(product, 'setup_fee', 0.0)) if getattr(product, 'setup_fee', None) else 0.0,
                    'currency': getattr(product, 'currency', 'INR'),
                    'tax_rate': float(getattr(product, 'tax_rate', 0.0)) if getattr(product, 'tax_rate', None) else 0.0,
                    'min_subscription_period': getattr(product, 'min_subscription_period', 1),
                    'max_subscription_period': getattr(product, 'max_subscription_period', None),
                    'auto_renewal': getattr(product, 'auto_renewal', True),
                    'max_users': getattr(product, 'max_users', None),
                    'pricing_model': getattr(product, 'pricing_model', 'fixed'),
                    'price_per_user': float(getattr(product, 'price_per_user', 0.0)) if getattr(product, 'price_per_user', None) else None,
                    'base_users': getattr(product, 'base_users', 1),
                    'created_at': product.created_at,
                    'updated_at': product.updated_at
                }
                product_response = ProductResponse(**product_dict)
            except Exception as e:
                logger.warning(f"Error serializing product {product.id}: {e}")
        
        # Manually serialize to handle None values
                # Get status and map 'inactive' to 'expired'
                sub_status = safe_get_attr(subscription, 'status', 'active')
                if sub_status == 'inactive':
                    sub_status = 'expired'
                
                sub_dict = {
                    'id': subscription.id,
                    'customer_id': subscription.customer_id,
                    'product_id': subscription.product_id,
                    'status': sub_status,
            'start_date': subscription.start_date,
            'end_date': safe_get_attr(subscription, 'end_date'),
            'next_billing_date': safe_get_attr(subscription, 'next_billing_date'),
            'amount': float(safe_get_attr(subscription, 'amount', 0.0)),
            'num_users': safe_get_attr(subscription, 'num_users', 1),
            'billing_cycle': safe_get_attr(subscription, 'billing_cycle'),
            'currency': safe_get_attr(subscription, 'currency', 'INR'),
            'tax_rate': float(safe_get_attr(subscription, 'tax_rate', 0.0)),
            'base_amount': float(safe_get_attr(subscription, 'base_amount')) if safe_get_attr(subscription, 'base_amount') is not None else None,
            'user_amount': float(safe_get_attr(subscription, 'user_amount', 0.0)),
            'tax_amount': float(safe_get_attr(subscription, 'tax_amount', 0.0)),
            'setup_fee': float(safe_get_attr(subscription, 'setup_fee', 0.0)),
            'cancellation_date': safe_get_attr(subscription, 'cancellation_date'),
            'cancellation_reason': safe_get_attr(subscription, 'cancellation_reason'),
            'renewal_count': safe_get_attr(subscription, 'renewal_count', 0),
            'last_renewal_date': safe_get_attr(subscription, 'last_renewal_date'),
            'created_at': subscription.created_at,
            'updated_at': subscription.updated_at,
            'customer': customer_response,
            'product': product_response
        }
        return SubscriptionResponse(**sub_dict)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching subscription {subscription_id}: {e}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Error fetching subscription: {str(e)}")

@router.get("/customer/{customer_id}", response_model=List[SubscriptionResponse])
def get_customer_subscriptions(customer_id: int, db: Session = Depends(get_db)):
    """Get all subscriptions for a customer"""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer.subscriptions

@router.post("/", response_model=SubscriptionResponse)
async def create_subscription_endpoint(
    subscription: SubscriptionCreate, 
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_staff)
):
    """Create new subscription - Requires admin or staff role"""
    ip_address = get_client_ip(request)
    user_agent = get_user_agent(request)
    
    # Validate customer exists
    customer = db.query(Customer).filter(Customer.id == subscription.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Validate product exists
    product = db.query(Product).filter(Product.id == subscription.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Create subscription using service
    db_subscription = create_subscription(db, subscription, product)
    
    # Audit trail logging (include all new fields)
    log_create(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        resource_type="Subscription",
        resource_id=db_subscription.id,
        new_values={
            "customer_id": db_subscription.customer_id,
            "product_id": db_subscription.product_id,
            "status": db_subscription.status,
            "start_date": db_subscription.start_date.isoformat() if db_subscription.start_date else None,
            "end_date": db_subscription.end_date.isoformat() if db_subscription.end_date else None,
            "amount": float(db_subscription.amount) if db_subscription.amount else None,
            "num_users": db_subscription.num_users,
            "billing_cycle": db_subscription.billing_cycle,
            "currency": db_subscription.currency,
            "tax_rate": float(db_subscription.tax_rate) if db_subscription.tax_rate else 0.0,
            "base_amount": float(db_subscription.base_amount) if db_subscription.base_amount else None,
            "user_amount": float(db_subscription.user_amount) if db_subscription.user_amount else 0.0,
            "tax_amount": float(db_subscription.tax_amount) if db_subscription.tax_amount else 0.0,
            "setup_fee": float(db_subscription.setup_fee) if db_subscription.setup_fee else 0.0
        },
        ip_address=ip_address,
        user_agent=user_agent,
        message=f"Subscription created for customer '{customer.name}' - product '{product.name}' ({db_subscription.num_users} users)"
    )
    
    # Queue welcome email in background (non-blocking)
    try:
        job_id = enqueue_email_task(
            customer_id=customer.id,
            email_type='subscription_created',
            subscription_id=db_subscription.id
        )
        logger.info(f"Welcome email queued: job_id={job_id} for customer {customer.id}")
    except Exception as e:
        logger.error(f"Failed to queue subscription created email: {str(e)}")
        # Don't fail subscription creation if email queueing fails
    
    return db_subscription

@router.put("/{subscription_id}", response_model=SubscriptionResponse)
async def update_subscription(
    subscription_id: int, 
    subscription: SubscriptionUpdate, 
    request: Request, 
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_staff)
):
    """Update subscription - Requires admin or staff role"""
    ip_address = get_client_ip(request)
    
    db_subscription = db.query(Subscription).filter(Subscription.id == subscription_id).first()
    if not db_subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    
    # Store old status and values for comparison (include all new fields)
    old_status = db_subscription.status
    old_values = {
        "customer_id": db_subscription.customer_id,
        "product_id": db_subscription.product_id,
        "status": db_subscription.status,
        "start_date": db_subscription.start_date.isoformat() if db_subscription.start_date else None,
        "end_date": db_subscription.end_date.isoformat() if db_subscription.end_date else None,
        "next_billing_date": db_subscription.next_billing_date.isoformat() if db_subscription.next_billing_date else None,
        "amount": float(db_subscription.amount) if db_subscription.amount else None,
        "num_users": db_subscription.num_users,
        "billing_cycle": db_subscription.billing_cycle,
        "currency": db_subscription.currency,
        "tax_rate": float(db_subscription.tax_rate) if db_subscription.tax_rate else 0.0,
        "base_amount": float(db_subscription.base_amount) if db_subscription.base_amount else None,
        "user_amount": float(db_subscription.user_amount) if db_subscription.user_amount else 0.0,
        "tax_amount": float(db_subscription.tax_amount) if db_subscription.tax_amount else 0.0,
        "setup_fee": float(db_subscription.setup_fee) if db_subscription.setup_fee else 0.0,
        "cancellation_date": db_subscription.cancellation_date.isoformat() if db_subscription.cancellation_date else None,
        "cancellation_reason": db_subscription.cancellation_reason,
        "renewal_count": db_subscription.renewal_count,
        "last_renewal_date": db_subscription.last_renewal_date.isoformat() if db_subscription.last_renewal_date else None
    }
    
    update_data = subscription.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_subscription, field, value)
    
    db.commit()
    db.refresh(db_subscription)
    
    user_agent = get_user_agent(request)
    
    # Get customer and product for logging
    customer = db.query(Customer).filter(Customer.id == db_subscription.customer_id).first()
    product = db.query(Product).filter(Product.id == db_subscription.product_id).first()
    
    # Log subscription update (existing log service)
    action_msg = f"Subscription updated: {customer.name if customer else 'N/A'} - {product.name if product else 'N/A'} (ID: {subscription_id})"
    if 'status' in update_data and old_status != db_subscription.status:
        action_msg += f" | Status changed: {old_status} → {db_subscription.status}"
    
    create_log(
        db=db,
        level="INFO",
        category="User Activity",
        action="Subscription Updated",
        message=action_msg,
        user_id=current_user.id,
        user_email=current_user.email,
        ip_address=ip_address,
        status="Success",
        details={
            "subscription_id": subscription_id,
            "old_status": old_status,
            "new_status": db_subscription.status if 'status' in update_data else old_status,
            "updated_fields": list(update_data.keys()),
            "user_role": current_user.role
        }
    )
    
    # Handle cancellation date and reason when status changes to cancelled
    if 'status' in update_data and db_subscription.status == 'cancelled':
        if not db_subscription.cancellation_date:
            db_subscription.cancellation_date = datetime.utcnow()
        db.commit()
        db.refresh(db_subscription)
    
    # Handle renewal tracking when subscription is renewed
    if 'status' in update_data and old_status != 'active' and db_subscription.status == 'active':
        if db_subscription.renewal_count is None:
            db_subscription.renewal_count = 0
        db_subscription.renewal_count += 1
        db_subscription.last_renewal_date = datetime.utcnow()
        db.commit()
        db.refresh(db_subscription)
    
    # Audit trail logging
    new_values = {**old_values}
    for key, value in update_data.items():
        if key in ["start_date", "end_date", "next_billing_date", "cancellation_date", "last_renewal_date"]:
            new_values[key] = value.isoformat() if value else None
        elif key in ["amount", "base_amount", "user_amount", "tax_amount", "setup_fee", "tax_rate"]:
            new_values[key] = float(value) if value else None
        else:
            new_values[key] = value
    
    log_update(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        resource_type="Subscription",
        resource_id=subscription_id,
        old_values=old_values,
        new_values=new_values,
        ip_address=ip_address,
        user_agent=user_agent,
        message=f"Subscription #{subscription_id} updated"
    )
    
    # Queue email if status changed (non-blocking)
    if 'status' in update_data and old_status != db_subscription.status:
        try:
            email_type = None
            if db_subscription.status == 'cancelled':
                email_type = 'cancellation'
            elif db_subscription.status == 'expired':
                email_type = 'expired'
            
            if email_type:
                job_id = enqueue_email_task(
                    customer_id=db_subscription.customer_id,
                    email_type=email_type,
                    subscription_id=subscription_id
                )
                logger.info(f"Status change email queued: job_id={job_id}, type={email_type}")
                create_log(
                    db=db,
                    level="INFO",
                    category="Email",
                    action="Email Queued",
                    message=f"{email_type.capitalize()} email queued for: {customer.email if customer else 'N/A'}",
                    user_id=current_user.id,
                    user_email=current_user.email,
                    ip_address=ip_address,
                    status="Success",
                    details={"subscription_id": subscription_id, "job_id": job_id}
                )
        except Exception as e:
            logger.error(f"Failed to queue status change email: {str(e)}")
            create_log(
                db=db,
                level="WARNING",
                category="Email",
                action="Email Queue Failed",
                message=f"Failed to queue status change email: {str(e)}",
                user_id=current_user.id,
                user_email=current_user.email,
                ip_address=ip_address,
                status="Failed",
                details={"subscription_id": subscription_id, "error": str(e)}
            )
            # Don't fail update if email queueing fails
    
    return db_subscription

@router.delete("/{subscription_id}")
def delete_subscription(
    subscription_id: int, 
    request: Request, 
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_staff)
):
    """Delete subscription - Requires admin or staff role"""
    ip_address = get_client_ip(request)
    
    db_subscription = db.query(Subscription).filter(Subscription.id == subscription_id).first()
    if not db_subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    
    # Get customer and product for logging
    customer = db.query(Customer).filter(Customer.id == db_subscription.customer_id).first()
    product = db.query(Product).filter(Product.id == db_subscription.product_id).first()
    
    # Store old values for audit trail before deletion (include all new fields)
    old_values = {
        "customer_id": db_subscription.customer_id,
        "product_id": db_subscription.product_id,
        "status": db_subscription.status,
        "start_date": db_subscription.start_date.isoformat() if db_subscription.start_date else None,
        "end_date": db_subscription.end_date.isoformat() if db_subscription.end_date else None,
        "next_billing_date": db_subscription.next_billing_date.isoformat() if db_subscription.next_billing_date else None,
        "amount": float(db_subscription.amount) if db_subscription.amount else None,
        "num_users": db_subscription.num_users,
        "billing_cycle": db_subscription.billing_cycle,
        "currency": db_subscription.currency,
        "tax_rate": float(db_subscription.tax_rate) if db_subscription.tax_rate else 0.0,
        "base_amount": float(db_subscription.base_amount) if db_subscription.base_amount else None,
        "user_amount": float(db_subscription.user_amount) if db_subscription.user_amount else 0.0,
        "tax_amount": float(db_subscription.tax_amount) if db_subscription.tax_amount else 0.0,
        "setup_fee": float(db_subscription.setup_fee) if db_subscription.setup_fee else 0.0,
        "cancellation_date": db_subscription.cancellation_date.isoformat() if db_subscription.cancellation_date else None,
        "cancellation_reason": db_subscription.cancellation_reason,
        "renewal_count": db_subscription.renewal_count,
        "last_renewal_date": db_subscription.last_renewal_date.isoformat() if db_subscription.last_renewal_date else None
    }
    
    user_agent = get_user_agent(request)
    
    db.delete(db_subscription)
    db.commit()
    
    # Log subscription deletion (existing log service)
    create_log(
        db=db,
        level="INFO",
        category="User Activity",
        action="Subscription Deleted",
        message=f"Subscription deleted: {customer.name if customer else 'N/A'} - {product.name if product else 'N/A'} (ID: {subscription_id})",
        user_id=current_user.id,
        user_email=current_user.email,
        ip_address=ip_address,
        status="Success",
        details={"subscription_id": subscription_id, "user_role": current_user.role}
    )
    
    # Audit trail logging
    log_delete(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        resource_type="Subscription",
        resource_id=subscription_id,
        old_values=old_values,
        ip_address=ip_address,
        user_agent=user_agent,
        message=f"Subscription #{subscription_id} deleted"
    )
    
    return {"message": "Subscription deleted successfully"}

@router.get("/reports/summary")
def get_subscription_summary(
    status: str = None,
    customer_id: int = None,
    product_id: int = None,
    db: Session = Depends(get_db)
):
    """Get subscription reports with filters"""
    try:
        from app.schemas.subscription import SubscriptionResponse
        
        query = db.query(Subscription)
        
        if status:
            query = query.filter(Subscription.status == status)
        if customer_id:
            query = query.filter(Subscription.customer_id == customer_id)
        if product_id:
            query = query.filter(Subscription.product_id == product_id)
        
        subscriptions = query.all()
        
        # Calculate summary
        total_subscriptions = len(subscriptions)
        total_revenue = sum(float(sub.amount) if sub.amount else 0.0 for sub in subscriptions) if subscriptions else 0.0
        
        status_counts = {}
        for sub in subscriptions:
            sub_status = sub.status or 'active'
            # Map 'inactive' to 'expired' for backward compatibility
            if sub_status == 'inactive':
                sub_status = 'expired'
            status_counts[sub_status] = status_counts.get(sub_status, 0) + 1
        
        # Serialize subscriptions (handle None values gracefully)
        subscriptions_data = []
        for sub in subscriptions:
            try:
                # Helper function to safely get attribute with default
                def safe_get(attr_name, default=None):
                    try:
                        value = getattr(sub, attr_name, default)
                        return value if value is not None else default
                    except (AttributeError, KeyError):
                        return default
                
                # Build dict with safe None handling
                sub_dict = {
                    'id': sub.id,
                    'customer_id': sub.customer_id,
                    'product_id': sub.product_id,
                    'status': safe_get('status', 'active'),
                    'start_date': sub.start_date,
                    'end_date': safe_get('end_date'),
                    'next_billing_date': safe_get('next_billing_date'),
                    'amount': float(safe_get('amount', 0.0)),
                    'num_users': safe_get('num_users', 1),
                    'billing_cycle': safe_get('billing_cycle'),
                    'currency': safe_get('currency', 'INR'),
                    'tax_rate': float(safe_get('tax_rate', 0.0)),
                    'base_amount': float(safe_get('base_amount')) if safe_get('base_amount') is not None else None,
                    'user_amount': float(safe_get('user_amount', 0.0)),
                    'tax_amount': float(safe_get('tax_amount', 0.0)),
                    'setup_fee': float(safe_get('setup_fee', 0.0)),
                    'cancellation_date': safe_get('cancellation_date'),
                    'cancellation_reason': safe_get('cancellation_reason'),
                    'renewal_count': safe_get('renewal_count', 0),
                    'last_renewal_date': safe_get('last_renewal_date'),
                    'created_at': sub.created_at,
                    'updated_at': sub.updated_at
                }
                subscriptions_data.append(SubscriptionResponse(**sub_dict))
            except Exception as e:
                logger.warning(f"Error serializing subscription {sub.id}: {e}")
                logger.warning(traceback.format_exc())
                # Skip problematic subscriptions but continue processing others
                continue
        
        return {
            "total_subscriptions": total_subscriptions,
            "total_revenue": round(total_revenue, 2),
            "status_breakdown": status_counts,
            "subscriptions": subscriptions_data
        }
    except Exception as e:
        logger.error(f"Error generating subscription summary: {e}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Error generating subscription summary: {str(e)}")

