from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.product import Product
from app.models.user import User
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse
from app.services.log_service import create_log
from app.services.audit_service import log_create, log_update, log_delete
from app.utils.request_utils import get_client_ip, get_user_agent
from app.utils.permissions import require_admin_or_staff

router = APIRouter(prefix="/api/products", tags=["products"])

@router.get("/", response_model=List[ProductResponse])
def get_products(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all products"""
    products = db.query(Product).offset(skip).limit(limit).all()
    return products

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
    
    # Store old values for audit trail
    old_values = {
        "name": db_product.name,
        "description": db_product.description,
        "price": float(db_product.price),
        "billing_cycle": db_product.billing_cycle,
        "is_active": db_product.is_active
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

