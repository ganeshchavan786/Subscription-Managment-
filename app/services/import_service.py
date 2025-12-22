"""
Import Service
Handles CSV/Excel file parsing and data import
"""
import csv
import io
from typing import List, Dict, Tuple, Any
from sqlalchemy.orm import Session
from datetime import datetime
from app.models.customer import Customer
from app.models.product import Product
from app.models.subscription import Subscription
from app.models.customer import Customer as CustomerModel
from app.models.product import Product as ProductModel
from app.models.user import User
from app.services.subscription_service import create_subscription as create_subscription_service
from app.schemas.subscription import SubscriptionCreate


def parse_csv_file(file_content: bytes) -> List[Dict[str, str]]:
    """
    Parse CSV file content
    Returns list of dictionaries with row data
    """
    try:
        # Decode bytes to string
        content = file_content.decode('utf-8-sig')  # Handle BOM
        csv_reader = csv.DictReader(io.StringIO(content))
        rows = []
        for row in csv_reader:
            # Remove empty values and strip whitespace
            cleaned_row = {k.strip(): v.strip() if v else '' for k, v in row.items() if k}
            if any(cleaned_row.values()):  # Only add non-empty rows
                rows.append(cleaned_row)
        return rows
    except Exception as e:
        raise ValueError(f"Error parsing CSV file: {str(e)}")


def validate_customer_row(row: Dict[str, str], row_num: int) -> Tuple[bool, Dict[str, Any], List[str]]:
    """
    Validate a customer row
    Returns: (is_valid, cleaned_data, errors)
    """
    errors = []
    data = {}
    
    # Required fields
    if not row.get('name', '').strip():
        errors.append("Name is required")
    else:
        data['name'] = row['name'].strip()
    
    if not row.get('email', '').strip():
        errors.append("Email is required")
    else:
        email = row['email'].strip().lower()
        # Basic email validation
        if '@' not in email or '.' not in email.split('@')[1]:
            errors.append("Invalid email format")
        else:
            data['email'] = email
    
    # Optional fields
    data['phone'] = row.get('phone', '').strip() or None
    data['address'] = row.get('address', '').strip() or None
    data['is_active'] = row.get('is_active', 'true').strip().lower() in ['true', '1', 'yes', 'y']
    
    return len(errors) == 0, data, errors


def validate_product_row(row: Dict[str, str], row_num: int) -> Tuple[bool, Dict[str, Any], List[str]]:
    """
    Validate a product row
    Returns: (is_valid, cleaned_data, errors)
    """
    errors = []
    data = {}
    
    # Required fields
    if not row.get('name', '').strip():
        errors.append("Name is required")
    else:
        data['name'] = row['name'].strip()
    
    if not row.get('price', '').strip():
        errors.append("Price is required")
    else:
        try:
            price = float(row['price'].strip())
            if price < 0:
                errors.append("Price must be positive")
            else:
                data['price'] = price
        except ValueError:
            errors.append("Invalid price format")
    
    if not row.get('billing_cycle', '').strip():
        errors.append("Billing cycle is required")
    else:
        billing_cycle = row['billing_cycle'].strip().lower()
        if billing_cycle not in ['monthly', 'quarterly', 'yearly']:
            errors.append("Billing cycle must be: monthly, quarterly, or yearly")
        else:
            data['billing_cycle'] = billing_cycle
    
    # Optional fields
    data['description'] = row.get('description', '').strip() or None
    data['is_active'] = row.get('is_active', 'true').strip().lower() in ['true', '1', 'yes', 'y']
    
    return len(errors) == 0, data, errors


def validate_subscription_row(row: Dict[str, str], row_num: int, db: Session) -> Tuple[bool, Dict[str, Any], List[str]]:
    """
    Validate a subscription row
    Returns: (is_valid, cleaned_data, errors)
    """
    errors = []
    data = {}
    
    # Required fields
    if not row.get('customer_email', '').strip() and not row.get('customer_id', '').strip():
        errors.append("Either customer_email or customer_id is required")
    else:
        customer = None
        if row.get('customer_email', '').strip():
            email = row['customer_email'].strip().lower()
            customer = db.query(Customer).filter(Customer.email == email).first()
            if not customer:
                errors.append(f"Customer with email '{email}' not found")
        elif row.get('customer_id', '').strip():
            try:
                customer_id = int(row['customer_id'].strip())
                customer = db.query(Customer).filter(Customer.id == customer_id).first()
                if not customer:
                    errors.append(f"Customer with ID '{customer_id}' not found")
            except ValueError:
                errors.append("Invalid customer_id format")
        
        if customer:
            data['customer_id'] = customer.id
    
    if not row.get('product_name', '').strip() and not row.get('product_id', '').strip():
        errors.append("Either product_name or product_id is required")
    else:
        product = None
        if row.get('product_name', '').strip():
            name = row['product_name'].strip()
            product = db.query(Product).filter(Product.name == name).first()
            if not product:
                errors.append(f"Product with name '{name}' not found")
        elif row.get('product_id', '').strip():
            try:
                product_id = int(row['product_id'].strip())
                product = db.query(Product).filter(Product.id == product_id).first()
                if not product:
                    errors.append(f"Product with ID '{product_id}' not found")
            except ValueError:
                errors.append("Invalid product_id format")
        
        if product:
            data['product_id'] = product.id
            data['amount'] = product.price  # Use product price as default
    
    # Optional fields
    if row.get('amount', '').strip():
        try:
            amount = float(row['amount'].strip())
            if amount < 0:
                errors.append("Amount must be positive")
            else:
                data['amount'] = amount
        except ValueError:
            errors.append("Invalid amount format")
    
    if row.get('status', '').strip():
        status = row['status'].strip().lower()
        if status not in ['active', 'cancelled', 'expired', 'suspended']:
            errors.append("Status must be: active, cancelled, expired, or suspended")
        else:
            data['status'] = status
    else:
        data['status'] = 'active'
    
    # Date fields
    if row.get('start_date', '').strip():
        try:
            data['start_date'] = datetime.strptime(row['start_date'].strip(), '%Y-%m-%d')
        except ValueError:
            try:
                data['start_date'] = datetime.strptime(row['start_date'].strip(), '%d-%m-%Y')
            except ValueError:
                errors.append("Invalid start_date format (use YYYY-MM-DD or DD-MM-YYYY)")
    else:
        data['start_date'] = datetime.utcnow()
    
    if row.get('end_date', '').strip():
        try:
            data['end_date'] = datetime.strptime(row['end_date'].strip(), '%Y-%m-%d')
        except ValueError:
            try:
                data['end_date'] = datetime.strptime(row['end_date'].strip(), '%d-%m-%Y')
            except ValueError:
                errors.append("Invalid end_date format (use YYYY-MM-DD or DD-MM-YYYY)")
    
    return len(errors) == 0, data, errors


def process_csv_import_file(db: Session, file_path: str, import_type: str, user_id: int = None) -> Dict[str, Any]:
    """
    Process CSV import from saved file
    This function is called from background worker
    
    Args:
        db: Database session
        file_path: Path to saved CSV file
        import_type: Type of import (customers, products, subscriptions)
        user_id: User performing the import
    
    Returns:
        dict: Import result with success_count, error_count, errors
    """
    import os
    
    try:
        # Read file
        with open(file_path, 'r', encoding='utf-8-sig') as f:
            file_content = f.read().encode('utf-8')
        
        # Parse CSV
        rows = parse_csv_file(file_content)
        
        if not rows:
            return {
                'success_count': 0,
                'error_count': 0,
                'errors': [{'row': 0, 'data': {}, 'errors': ['CSV file is empty']}]
            }
        
        # Import based on type
        if import_type == 'customers':
            user = db.query(User).filter(User.id == user_id).first() if user_id else None
            result = import_customers(
                db=db,
                rows=rows,
                user_id=user_id,
                user_email=user.email if user else None
            )
        elif import_type == 'products':
            user = db.query(User).filter(User.id == user_id).first() if user_id else None
            result = import_products(
                db=db,
                rows=rows,
                user_id=user_id,
                user_email=user.email if user else None
            )
        elif import_type == 'subscriptions':
            user = db.query(User).filter(User.id == user_id).first() if user_id else None
            result = import_subscriptions(
                db=db,
                rows=rows,
                user_id=user_id,
                user_email=user.email if user else None
            )
        else:
            raise ValueError(f"Unknown import type: {import_type}")
        
        # Clean up file after processing
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            pass  # Don't fail if file deletion fails
        
        return result
        
    except Exception as e:
        # Clean up file on error
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except:
            pass
        raise


def import_customers(db: Session, rows: List[Dict[str, str]], user_id: int = None, user_email: str = None) -> Dict[str, Any]:
    """
    Import customers from CSV data
    Returns: {success_count, error_count, errors: [{row, errors}]}
    """
    success_count = 0
    error_count = 0
    errors = []
    
    for idx, row in enumerate(rows, start=2):  # Start at 2 (row 1 is header)
        is_valid, data, validation_errors = validate_customer_row(row, idx)
        
        if not is_valid:
            error_count += 1
            errors.append({
                'row': idx,
                'data': row,
                'errors': validation_errors
            })
            continue
        
        # Check if customer already exists
        existing = db.query(Customer).filter(Customer.email == data['email']).first()
        if existing:
            error_count += 1
            errors.append({
                'row': idx,
                'data': row,
                'errors': [f"Customer with email '{data['email']}' already exists"]
            })
            continue
        
        # Create customer
        try:
            customer = Customer(**data)
            db.add(customer)
            db.commit()
            db.refresh(customer)
            success_count += 1
        except Exception as e:
            db.rollback()
            error_count += 1
            errors.append({
                'row': idx,
                'data': row,
                'errors': [f"Database error: {str(e)}"]
            })
    
    return {
        'success_count': success_count,
        'error_count': error_count,
        'errors': errors
    }


def import_products(db: Session, rows: List[Dict[str, str]], user_id: int = None, user_email: str = None) -> Dict[str, Any]:
    """
    Import products from CSV data
    Returns: {success_count, error_count, errors: [{row, errors}]}
    """
    success_count = 0
    error_count = 0
    errors = []
    
    for idx, row in enumerate(rows, start=2):  # Start at 2 (row 1 is header)
        is_valid, data, validation_errors = validate_product_row(row, idx)
        
        if not is_valid:
            error_count += 1
            errors.append({
                'row': idx,
                'data': row,
                'errors': validation_errors
            })
            continue
        
        # Check if product already exists (by name)
        existing = db.query(Product).filter(Product.name == data['name']).first()
        if existing:
            error_count += 1
            errors.append({
                'row': idx,
                'data': row,
                'errors': [f"Product with name '{data['name']}' already exists"]
            })
            continue
        
        # Create product
        try:
            product = Product(**data)
            db.add(product)
            db.commit()
            db.refresh(product)
            success_count += 1
        except Exception as e:
            db.rollback()
            error_count += 1
            errors.append({
                'row': idx,
                'data': row,
                'errors': [f"Database error: {str(e)}"]
            })
    
    return {
        'success_count': success_count,
        'error_count': error_count,
        'errors': errors
    }


def import_subscriptions(db: Session, rows: List[Dict[str, str]], user_id: int = None, user_email: str = None) -> Dict[str, Any]:
    """
    Import subscriptions from CSV data
    Returns: {success_count, error_count, errors: [{row, errors}]}
    """
    success_count = 0
    error_count = 0
    errors = []
    
    for idx, row in enumerate(rows, start=2):  # Start at 2 (row 1 is header)
        is_valid, data, validation_errors = validate_subscription_row(row, idx, db)
        
        if not is_valid:
            error_count += 1
            errors.append({
                'row': idx,
                'data': row,
                'errors': validation_errors
            })
            continue
        
        # Create subscription
        try:
            product = db.query(Product).filter(Product.id == data['product_id']).first()
            if not product:
                error_count += 1
                errors.append({
                    'row': idx,
                    'data': row,
                    'errors': ["Product not found"]
                })
                continue
            
            subscription_data = SubscriptionCreate(
                customer_id=data['customer_id'],
                product_id=data['product_id'],
                status=data.get('status', 'active'),
                start_date=data.get('start_date', datetime.utcnow()),
                end_date=data.get('end_date'),
                amount=data.get('amount', product.price)
            )
            
            subscription = create_subscription_service(db, subscription_data, product)
            success_count += 1
        except Exception as e:
            db.rollback()
            error_count += 1
            errors.append({
                'row': idx,
                'data': row,
                'errors': [f"Database error: {str(e)}"]
            })
    
    return {
        'success_count': success_count,
        'error_count': error_count,
        'errors': errors
    }

