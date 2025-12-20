from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List
import logging
from app.database import get_db
from app.models.subscription import Subscription
from app.models.product import Product
from app.models.customer import Customer
from app.schemas.subscription import SubscriptionCreate, SubscriptionUpdate, SubscriptionResponse
from app.services.subscription_service import create_subscription
from app.services.email_service import (
    send_subscription_created_email,
    send_cancellation_email,
    send_expiration_email
)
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
    # If customer role, filter by customer_id
    if current_user.role == "customer":
        if not current_user.customer_id:
            return []  # Customer without linked customer_id has no subscriptions
        subscriptions = db.query(Subscription).filter(
            Subscription.customer_id == current_user.customer_id
        ).offset(skip).limit(limit).all()
    else:
        # Admin and Staff see all subscriptions
        subscriptions = db.query(Subscription).offset(skip).limit(limit).all()
    
    return subscriptions

@router.get("/{subscription_id}", response_model=SubscriptionResponse)
def get_subscription(subscription_id: int, db: Session = Depends(get_db)):
    """Get subscription by ID"""
    subscription = db.query(Subscription).filter(Subscription.id == subscription_id).first()
    if not subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    return subscription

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
    
    # Audit trail logging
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
            "amount": float(db_subscription.amount) if db_subscription.amount else None
        },
        ip_address=ip_address,
        user_agent=user_agent,
        message=f"Subscription created for customer '{customer.name}' - product '{product.name}'"
    )
    
    # Send welcome email (non-blocking)
    try:
        # Reload customer and product with relationships
        db.refresh(db_subscription)
        db.refresh(customer)
        db.refresh(product)
        await send_subscription_created_email(customer, db_subscription, product)
    except Exception as e:
        logger.error(f"Failed to send subscription created email: {str(e)}")
        # Don't fail subscription creation if email fails
    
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
    
    # Store old status and values for comparison
    old_status = db_subscription.status
    old_values = {
        "customer_id": db_subscription.customer_id,
        "product_id": db_subscription.product_id,
        "status": db_subscription.status,
        "start_date": db_subscription.start_date.isoformat() if db_subscription.start_date else None,
        "end_date": db_subscription.end_date.isoformat() if db_subscription.end_date else None,
        "next_billing_date": db_subscription.next_billing_date.isoformat() if db_subscription.next_billing_date else None,
        "amount": float(db_subscription.amount) if db_subscription.amount else None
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
    
    # Audit trail logging
    new_values = {**old_values}
    for key, value in update_data.items():
        if key == "start_date" or key == "end_date" or key == "next_billing_date":
            new_values[key] = value.isoformat() if value else None
        elif key == "amount":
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
    
    # Send email if status changed
    if 'status' in update_data and old_status != db_subscription.status:
        try:
            if db_subscription.status == 'cancelled':
                await send_cancellation_email(customer, db_subscription, product)
                create_log(
                    db=db,
                    level="INFO",
                    category="Email",
                    action="Email Sent",
                    message=f"Cancellation email sent to: {customer.email if customer else 'N/A'}",
                    user_id=current_user.id,
                    user_email=current_user.email,
                    ip_address=ip_address,
                    status="Success",
                    details={"subscription_id": subscription_id}
                )
            elif db_subscription.status == 'expired':
                await send_expiration_email(customer, db_subscription, product)
                create_log(
                    db=db,
                    level="INFO",
                    category="Email",
                    action="Email Sent",
                    message=f"Expiration email sent to: {customer.email if customer else 'N/A'}",
                    user_id=current_user.id,
                    user_email=current_user.email,
                    ip_address=ip_address,
                    status="Success",
                    details={"subscription_id": subscription_id}
                )
        except Exception as e:
            logger.error(f"Failed to send status change email: {str(e)}")
            create_log(
                db=db,
                level="WARNING",
                category="Email",
                action="Email Failed",
                message=f"Failed to send status change email: {str(e)}",
                user_id=user_id,
                user_email=user_email,
                ip_address=ip_address,
                status="Failed",
                details={"subscription_id": subscription_id, "error": str(e)}
            )
            # Don't fail update if email fails
    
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
    
    # Store old values for audit trail before deletion
    old_values = {
        "customer_id": db_subscription.customer_id,
        "product_id": db_subscription.product_id,
        "status": db_subscription.status,
        "start_date": db_subscription.start_date.isoformat() if db_subscription.start_date else None,
        "end_date": db_subscription.end_date.isoformat() if db_subscription.end_date else None,
        "next_billing_date": db_subscription.next_billing_date.isoformat() if db_subscription.next_billing_date else None,
        "amount": float(db_subscription.amount) if db_subscription.amount else None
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
    total_revenue = sum(sub.amount for sub in subscriptions) if subscriptions else 0.0
    
    status_counts = {}
    for sub in subscriptions:
        status_counts[sub.status] = status_counts.get(sub.status, 0) + 1
    
    # Serialize subscriptions
    subscriptions_data = [SubscriptionResponse.model_validate(sub) for sub in subscriptions]
    
    return {
        "total_subscriptions": total_subscriptions,
        "total_revenue": total_revenue,
        "status_breakdown": status_counts,
        "subscriptions": subscriptions_data
    }

