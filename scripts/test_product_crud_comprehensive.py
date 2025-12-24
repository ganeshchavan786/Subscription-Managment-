#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Comprehensive Product CRUD Testing Script

This script performs comprehensive testing of Product CRUD operations:
- 25 Product CREATE operations
- 25 Product UPDATE operations
- 5 Product DELETE operations
- Audit log verification for each operation

Usage:
    python scripts/test_product_crud_comprehensive.py
"""

import sys
import os
import random
import string
from pathlib import Path
from datetime import datetime

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.database import SessionLocal
from app.models.product import Product
from app.models.audit_trail import AuditTrail
from app.models.user import User
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('test_product_crud.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# Test data templates
PRODUCT_NAMES = [
    "Dental Practice Management", "Patient Records System", "Appointment Scheduler",
    "Billing & Invoicing", "Inventory Management", "Treatment Planning",
    "X-Ray Management", "Lab Integration", "Insurance Claims", "Payment Processing",
    "Staff Management", "Reporting Dashboard", "Mobile App Access", "Cloud Backup",
    "Multi-Location Support", "Patient Portal", "Telemedicine", "E-Prescription",
    "Analytics Suite", "API Access", "White Label", "Enterprise Edition",
    "Professional Plan", "Starter Package", "Premium Subscription"
]

CATEGORIES = [
    "Dental Software", "Practice Management", "Patient Management", "Billing",
    "Scheduling", "Clinical", "Administrative", "Integration", "Analytics"
]

PRODUCT_TYPES = ["Subscription", "One-Time", "Add-on", "Trial", "Free"]
BILLING_CYCLES = ["monthly", "quarterly", "yearly", "one-time"]
CURRENCIES = ["INR", "USD", "EUR", "GBP"]

def generate_product_code(index):
    """Generate unique product code."""
    return f"PROD-{str(index).zfill(4)}"

def generate_random_product(index, is_update=False):
    """Generate random product data."""
    product_type = random.choice(PRODUCT_TYPES)
    billing_cycle = random.choice(BILLING_CYCLES)
    
    # Adjust billing cycle for One-Time products
    if product_type == "One-Time":
        billing_cycle = "one-time"
    
    return {
        "name": f"{random.choice(PRODUCT_NAMES)} {index}",
        "description": f"Comprehensive {random.choice(CATEGORIES).lower()} solution for dental practices. Includes all essential features.",
        "price": round(random.uniform(500, 50000), 2),
        "billing_cycle": billing_cycle,
        "is_active": random.choice([True, True, True, False]),  # 75% active
        "product_code": generate_product_code(index) if not is_update else None,
        "category": random.choice(CATEGORIES),
        "product_type": product_type,
        "trial_period_days": random.choice([0, 0, 0, 7, 14, 30]),  # Mostly no trial
        "setup_fee": round(random.uniform(0, 5000), 2) if random.random() > 0.5 else 0.0,
        "currency": random.choice(CURRENCIES),
        "tax_rate": random.choice([0, 5, 12, 18, 28]),  # Common GST rates
        "min_subscription_period": random.choice([1, 3, 6, 12]),
        "max_subscription_period": random.choice([None, 12, 24, 36]) if product_type == "Subscription" else None,
        "auto_renewal": random.choice([True, True, False])  # Mostly auto-renewal
    }

def verify_audit_log(db, action, entity_type, entity_id, user_id=None):
    """Verify audit log entry exists."""
    try:
        query = db.query(AuditTrail).filter(
            AuditTrail.action == action,
            AuditTrail.resource_type == entity_type,
            AuditTrail.resource_id == entity_id
        )
        
        if user_id:
            query = query.filter(AuditTrail.user_id == user_id)
        
        log_entry = query.order_by(AuditTrail.timestamp.desc()).first()
        
        if log_entry:
            logger.info(f"   [OK] Audit log found: {action} {entity_type} #{entity_id}")
            return True
        else:
            logger.warning(f"   [WARN] Audit log NOT found: {action} {entity_type} #{entity_id}")
            return False
    except Exception as e:
        logger.error(f"   [ERROR] Error checking audit log: {e}")
        return False

def test_create_products(db, count=25):
    """Test creating products."""
    logger.info("=" * 80)
    logger.info(f"TEST 1: Creating {count} Products")
    logger.info("=" * 80)
    
    created_products = []
    success_count = 0
    fail_count = 0
    
    # Get admin user for audit logs
    admin_user = db.query(User).filter(User.role == 'admin').first()
    user_id = admin_user.id if admin_user else None
    
    for i in range(1, count + 1):
        try:
            product_data = generate_random_product(i, is_update=False)
            product = Product(**product_data)
            
            db.add(product)
            db.commit()
            db.refresh(product)
            
            created_products.append(product)
            success_count += 1
            
            logger.info(f"[OK] [{i}/{count}] Created Product: {product.name} (ID: {product.id})")
            logger.info(f"   Code: {product.product_code}, Type: {product.product_type}, Price: {product.currency} {product.price}")
            
            # Verify audit log
            if verify_audit_log(db, "CREATE", "Product", product.id, user_id):
                logger.info(f"   [OK] Audit log verified")
            else:
                logger.warning(f"   [WARN] Audit log missing")
            
        except Exception as e:
            db.rollback()
            fail_count += 1
            logger.error(f"[ERROR] [{i}/{count}] Failed to create product: {e}")
            import traceback
            traceback.print_exc()
    
    logger.info("=" * 80)
    logger.info(f"CREATE Summary: {success_count} successful, {fail_count} failed")
    logger.info("=" * 80)
    
    return created_products

def test_update_products(db, products, count=25):
    """Test updating products."""
    logger.info("=" * 80)
    logger.info(f"TEST 2: Updating {count} Products")
    logger.info("=" * 80)
    
    if len(products) < count:
        logger.warning(f"⚠️  Only {len(products)} products available, updating all")
        count = len(products)
    
    success_count = 0
    fail_count = 0
    
    # Get admin user for audit logs
    admin_user = db.query(User).filter(User.role == 'admin').first()
    user_id = admin_user.id if admin_user else None
    
    for i in range(count):
        try:
            product = products[i]
            original_name = product.name
            
            # Generate update data
            update_data = generate_random_product(i + 100, is_update=True)
            # Don't update product_code in updates
            update_data.pop('product_code', None)
            
            # Update product fields
            for key, value in update_data.items():
                setattr(product, key, value)
            
            db.commit()
            db.refresh(product)
            
            success_count += 1
            logger.info(f"[OK] [{i+1}/{count}] Updated Product: {original_name} -> {product.name} (ID: {product.id})")
            logger.info(f"   New Price: {product.currency} {product.price}, Type: {product.product_type}")
            
            # Verify audit log
            if verify_audit_log(db, "UPDATE", "Product", product.id, user_id):
                logger.info(f"   [OK] Audit log verified")
            else:
                logger.warning(f"   [WARN] Audit log missing")
            
        except Exception as e:
            db.rollback()
            fail_count += 1
            logger.error(f"[ERROR] [{i+1}/{count}] Failed to update product: {e}")
            import traceback
            traceback.print_exc()
    
    logger.info("=" * 80)
    logger.info(f"UPDATE Summary: {success_count} successful, {fail_count} failed")
    logger.info("=" * 80)

def test_delete_products(db, products, count=5):
    """Test deleting products."""
    logger.info("=" * 80)
    logger.info(f"TEST 3: Deleting {count} Products")
    logger.info("=" * 80)
    
    if len(products) < count:
        logger.warning(f"⚠️  Only {len(products)} products available, deleting all")
        count = len(products)
    
    success_count = 0
    fail_count = 0
    
    # Get admin user for audit logs
    admin_user = db.query(User).filter(User.role == 'admin').first()
    user_id = admin_user.id if admin_user else None
    
    # Delete from the end to avoid index issues
    products_to_delete = products[-count:]
    
    for i, product in enumerate(products_to_delete):
        try:
            product_id = product.id
            product_name = product.name
            
            db.delete(product)
            db.commit()
            
            success_count += 1
            logger.info(f"[OK] [{i+1}/{count}] Deleted Product: {product_name} (ID: {product_id})")
            
            # Verify audit log
            if verify_audit_log(db, "DELETE", "Product", product_id, user_id):
                logger.info(f"   [OK] Audit log verified")
            else:
                logger.warning(f"   [WARN] Audit log missing")
            
        except Exception as e:
            db.rollback()
            fail_count += 1
            logger.error(f"[ERROR] [{i+1}/{count}] Failed to delete product: {e}")
            import traceback
            traceback.print_exc()
    
    logger.info("=" * 80)
    logger.info(f"DELETE Summary: {success_count} successful, {fail_count} failed")
    logger.info("=" * 80)

def main():
    """Main test function."""
    logger.info("🚀 Starting Comprehensive Product CRUD Testing")
    logger.info("=" * 80)
    logger.info(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 80)
    
    db = SessionLocal()
    created_products = []
    
    try:
        # Test 1: Create 25 products
        created_products = test_create_products(db, count=25)
        
        if not created_products:
            logger.error("[ERROR] No products created. Cannot proceed with update/delete tests.")
            return False
        
        # Test 2: Update 25 products
        test_update_products(db, created_products, count=25)
        
        # Test 3: Delete 5 products
        test_delete_products(db, created_products, count=5)
        
        # Final summary
        logger.info("=" * 80)
        logger.info("📊 FINAL SUMMARY")
        logger.info("=" * 80)
        
        remaining_count = db.query(Product).count()
        logger.info(f"[OK] Products remaining in database: {remaining_count}")
        
        # Count audit logs
        product_logs = db.query(AuditTrail).filter(AuditTrail.resource_type == "Product").count()
        logger.info(f"[OK] Total Product audit logs: {product_logs}")
        
        logger.info("=" * 80)
        logger.info("[OK] All tests completed!")
        logger.info("=" * 80)
        
        return True
        
    except Exception as e:
        logger.error(f"[ERROR] Test suite failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

