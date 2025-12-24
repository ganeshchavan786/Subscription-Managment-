from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy import inspect
from typing import List
from app.database import get_db, engine
from app.models.product import Product
from app.models.user import User
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse
from app.services.log_service import create_log
from app.services.audit_service import log_create, log_update, log_delete
from app.utils.request_utils import get_client_ip, get_user_agent
from app.utils.permissions import require_admin_or_staff
import logging
import traceback

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/products", tags=["products"])

@router.get("/", response_model=List[ProductResponse])
def get_products(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all products"""
    try:
        # Verify table schema before querying
        inspector = inspect(engine)
        if 'products' in inspector.get_table_names():
            columns = [col['name'] for col in inspector.get_columns('products')]
            required_cols = ['max_users', 'pricing_model', 'price_per_user', 'base_users']
            missing = [c for c in required_cols if c not in columns]
            if missing:
                logger.error(f"Missing columns in products table: {missing}")
                raise HTTPException(
                    status_code=500, 
                    detail=f"Database schema mismatch. Missing columns: {', '.join(missing)}. Please run migration script: python scripts/migrate_product_user_fields.py"
                )
        
        products = db.query(Product).offset(skip).limit(limit).all()
        return products
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching products: {e}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Error fetching products: {str(e)}")

@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get product by ID"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.post("/", response_model=ProductResponse)
def create_product(
    product: ProductCreate, 
    request: Request, 
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_staff)
):
    """Create new product - Requires admin or staff role"""
    ip_address = get_client_ip(request)
    user_agent = get_user_agent(request)
    
    db_product = Product(**product.dict())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    
    # Log product creation (existing log service)
    create_log(
        db=db,
        level="INFO",
        category="User Activity",
        action="Product Created",
        message=f"Product created: {product.name} (Price: ₹{product.price}, Cycle: {product.billing_cycle})",
        user_id=current_user.id,
        user_email=current_user.email,
        ip_address=ip_address,
        status="Success",
        details={"product_id": db_product.id, "product_name": product.name}
    )
    
    # Audit trail logging
    log_create(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        resource_type="Product",
        resource_id=db_product.id,
        new_values=product.dict(),
        ip_address=ip_address,
        user_agent=user_agent,
        message=f"Product '{product.name}' created"
    )
    
    return db_product

@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int, 
    product: ProductUpdate, 
    request: Request, 
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_staff)
):
    """Update product - Requires admin or staff role"""
    ip_address = get_client_ip(request)
    user_agent = get_user_agent(request)
    
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Store old values for audit trail (include all fields)
    old_values = {
        "name": db_product.name,
        "description": db_product.description,
        "price": float(db_product.price),
        "billing_cycle": db_product.billing_cycle,
        "is_active": db_product.is_active,
        "product_code": db_product.product_code,
        "category": db_product.category,
        "product_type": db_product.product_type,
        "trial_period_days": db_product.trial_period_days,
        "setup_fee": float(db_product.setup_fee) if db_product.setup_fee else 0.0,
        "currency": db_product.currency,
        "tax_rate": float(db_product.tax_rate) if db_product.tax_rate else 0.0,
        "min_subscription_period": db_product.min_subscription_period,
        "max_subscription_period": db_product.max_subscription_period,
        "auto_renewal": db_product.auto_renewal,
        "max_users": db_product.max_users,
        "pricing_model": db_product.pricing_model,
        "price_per_user": float(db_product.price_per_user) if db_product.price_per_user else None,
        "base_users": db_product.base_users
    }
    
    update_data = product.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_product, field, value)
    
    db.commit()
    db.refresh(db_product)
    
    # Log product update (existing log service)
    create_log(
        db=db,
        level="INFO",
        category="User Activity",
        action="Product Updated",
        message=f"Product updated: {db_product.name} (ID: {product_id})",
        user_id=current_user.id,
        user_email=current_user.email,
        ip_address=ip_address,
        status="Success",
        details={"product_id": product_id, "updated_fields": list(update_data.keys())}
    )
    
    # Audit trail logging
    log_update(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        resource_type="Product",
        resource_id=product_id,
        old_values=old_values,
        new_values={**old_values, **update_data},
        ip_address=ip_address,
        user_agent=user_agent,
        message=f"Product '{db_product.name}' updated"
    )
    
    return db_product

@router.delete("/{product_id}")
def delete_product(
    product_id: int, 
    request: Request, 
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_staff)
):
    """Delete product - Requires admin or staff role"""
    ip_address = get_client_ip(request)
    user_agent = get_user_agent(request)
    
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    product_name = db_product.name
    
    # Store old values for audit trail before deletion
    old_values = {
        "name": db_product.name,
        "description": db_product.description,
        "price": float(db_product.price),
        "billing_cycle": db_product.billing_cycle,
        "is_active": db_product.is_active
    }
    
    db.delete(db_product)
    db.commit()
    
    # Log product deletion (existing log service)
    create_log(
        db=db,
        level="INFO",
        category="User Activity",
        action="Product Deleted",
        message=f"Product deleted: {product_name} (ID: {product_id})",
        user_id=current_user.id,
        user_email=current_user.email,
        ip_address=ip_address,
        status="Success",
        details={"product_id": product_id}
    )
    
    # Audit trail logging
    log_delete(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        resource_type="Product",
        resource_id=product_id,
        old_values=old_values,
        ip_address=ip_address,
        user_agent=user_agent,
        message=f"Product '{product_name}' deleted"
    )
    
    return {"message": "Product deleted successfully"}

