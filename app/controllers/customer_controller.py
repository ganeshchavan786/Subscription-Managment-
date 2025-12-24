from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy import inspect
from typing import List
from app.database import get_db, engine
from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerUpdate, CustomerResponse
from app.services.log_service import create_log
from app.services.audit_service import log_create, log_update, log_delete
from app.utils.request_utils import get_client_ip, get_user_agent
from app.controllers.auth_controller import oauth2_scheme
from app.services.auth_service import verify_token, get_user_by_email
from app.utils.permissions import require_admin_or_staff, get_current_user
from app.models.user import User
from app.services.job_queue_service import enqueue_email_task
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/customers", tags=["customers"])

@router.get("/", response_model=List[CustomerResponse])
def get_customers(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_staff)
):
    """Get all customers - Requires admin or staff role"""
    try:
        # Verify table schema before querying
        inspector = inspect(engine)
        if 'customers' in inspector.get_table_names():
            columns = [col['name'] for col in inspector.get_columns('customers')]
            required_cols = ['company_name', 'contact_person', 'city', 'state', 'pincode', 
                           'customer_type', 'gst_number', 'alternate_email', 'alternate_phone', 'customer_tier']
            missing = [c for c in required_cols if c not in columns]
            if missing:
                logger.error(f"Missing columns in customers table: {missing}")
                raise HTTPException(
                    status_code=500, 
                    detail=f"Database schema mismatch. Missing columns: {', '.join(missing)}. Please run migration script."
                )
        
        customers = db.query(Customer).offset(skip).limit(limit).all()
        # Pydantic will handle None values through field validators with defaults
        return customers
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching customers: {str(e)}", exc_info=True)
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Error fetching customers: {str(e)}")

@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(
    customer_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_staff)
):
    """Get customer by ID - Requires admin or staff role"""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer

@router.post("/", response_model=CustomerResponse)
def create_customer(
    customer: CustomerCreate, 
    request: Request, 
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_staff)
):
    """Create new customer - Requires admin or staff role"""
    ip_address = get_client_ip(request)
    
    # Check if email already exists
    existing = db.query(Customer).filter(Customer.email == customer.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    db_customer = Customer(**customer.dict())
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    
    user_agent = get_user_agent(request)
    
    # Log customer creation (existing log service)
    create_log(
        db=db,
        level="INFO",
        category="User Activity",
        action="Customer Created",
        message=f"Customer created: {customer.name} ({customer.email})",
        user_id=current_user.id,
        user_email=current_user.email,
        ip_address=ip_address,
        status="Success",
        details={"customer_id": db_customer.id, "customer_name": customer.name, "user_role": current_user.role}
    )
    
    # Audit trail logging
    log_create(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        resource_type="Customer",
        resource_id=db_customer.id,
        new_values=customer.dict(),
        ip_address=ip_address,
        user_agent=user_agent,
        message=f"Customer '{customer.name}' created"
    )
    
    # Queue welcome email in background (if customer has email)
    try:
        if db_customer.email:
            job_id = enqueue_email_task(
                customer_id=db_customer.id,
                email_type='welcome',
                user_email=db_customer.email,
                user_name=db_customer.name,
                role='customer'
            )
            logger.info(f"Welcome email queued: job_id={job_id} for customer {db_customer.id}")
    except Exception as e:
        logger.error(f"Failed to queue welcome email: {str(e)}")
        # Don't fail customer creation if email queueing fails
    
    return db_customer

@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: int, 
    customer: CustomerUpdate, 
    request: Request, 
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_staff)
):
    """Update customer - Requires admin or staff role"""
    ip_address = get_client_ip(request)
    
    db_customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not db_customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    old_name = db_customer.name
    update_data = customer.dict(exclude_unset=True)
    
    # Store old values for audit trail
    old_values = {
        "name": db_customer.name,
        "email": db_customer.email,
        "phone": db_customer.phone,
        "address": db_customer.address,
        "is_active": db_customer.is_active
    }
    
    for field, value in update_data.items():
        setattr(db_customer, field, value)
    
    db.commit()
    db.refresh(db_customer)
    
    user_agent = get_user_agent(request)
    
    # Log customer update (existing log service)
    create_log(
        db=db,
        level="INFO",
        category="User Activity",
        action="Customer Updated",
        message=f"Customer updated: {db_customer.name} (ID: {customer_id})",
        user_id=current_user.id,
        user_email=current_user.email,
        ip_address=ip_address,
        status="Success",
        details={"customer_id": customer_id, "updated_fields": list(update_data.keys()), "user_role": current_user.role}
    )
    
    # Audit trail logging
    log_update(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        resource_type="Customer",
        resource_id=customer_id,
        old_values=old_values,
        new_values={**old_values, **update_data},
        ip_address=ip_address,
        user_agent=user_agent,
        message=f"Customer '{db_customer.name}' updated"
    )
    
    return db_customer

@router.delete("/{customer_id}")
def delete_customer(
    customer_id: int, 
    request: Request, 
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_staff)
):
    """Delete customer - Requires admin or staff role"""
    ip_address = get_client_ip(request)
    
    db_customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not db_customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    customer_name = db_customer.name
    customer_email = db_customer.email
    
    # Store old values for audit trail before deletion
    old_values = {
        "name": db_customer.name,
        "email": db_customer.email,
        "phone": db_customer.phone,
        "address": db_customer.address,
        "is_active": db_customer.is_active
    }
    
    user_agent = get_user_agent(request)
    
    db.delete(db_customer)
    db.commit()
    
    # Log customer deletion (existing log service)
    create_log(
        db=db,
        level="INFO",
        category="User Activity",
        action="Customer Deleted",
        message=f"Customer deleted: {customer_name} ({customer_email})",
        user_id=current_user.id,
        user_email=current_user.email,
        ip_address=ip_address,
        status="Success",
        details={"customer_id": customer_id, "user_role": current_user.role}
    )
    
    # Audit trail logging
    log_delete(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        resource_type="Customer",
        resource_id=customer_id,
        old_values=old_values,
        ip_address=ip_address,
        user_agent=user_agent,
        message=f"Customer '{customer_name}' deleted"
    )
    
    return {"message": "Customer deleted successfully"}

