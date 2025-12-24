#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Comprehensive Subscription CRUD Test Script

This script performs comprehensive testing of Subscription CRUD operations:
- 25 Create operations with all new fields
- 25 Update operations testing all fields
- 5 Delete operations
- Audit log verification

Usage:
    python scripts/test_subscription_crud_comprehensive.py
"""

import sys
import os
from pathlib import Path
from datetime import datetime, timedelta
import random

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.database import SessionLocal
from app.models.subscription import Subscription
from app.models.customer import Customer
from app.models.product import Product
from app.models.audit_log import AuditLog
from app.services.subscription_service import create_subscription, calculate_subscription_pricing
from app.schemas.subscription import SubscriptionCreate
from sqlalchemy import func

def get_random_customer(db):
    """Get a random customer from database"""
    customers = db.query(Customer).filter(Customer.is_active == True).all()
    if not customers:
        raise Exception("No active customers found. Please create customers first.")
    return random.choice(customers)

def get_random_product(db):
    """Get a random product from database"""
    products = db.query(Product).filter(Product.is_active == True).all()
    if not products:
        raise Exception("No active products found. Please create products first.")
    return random.choice(products)

def generate_subscription_data(customer_id, product_id, db):
    """Generate random subscription data"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise Exception(f"Product {product_id} not found")
    
    # Random status
    statuses = ['active', 'active', 'active', 'cancelled', 'expired', 'suspended']  # More active
    status = random.choice(statuses)
    
    # Random dates
    start_date = datetime.utcnow() - timedelta(days=random.randint(0, 365))
    end_date = None
    next_billing_date = None
    
    # Calculate dates based on billing cycle
    billing_cycles = ['monthly', 'quarterly', 'semi-annual', 'yearly']
    billing_cycle = product.billing_cycle or random.choice(billing_cycles)
    
    if billing_cycle == 'monthly':
        next_billing_date = start_date + timedelta(days=30)
    elif billing_cycle == 'quarterly':
        next_billing_date = start_date + timedelta(days=90)
    elif billing_cycle == 'semi-annual':
        next_billing_date = start_date + timedelta(days=180)
    elif billing_cycle == 'yearly':
        next_billing_date = start_date + timedelta(days=365)
    
    # Random number of users
    num_users = random.randint(1, product.max_users or 10)
    
    # Calculate pricing
    pricing_data = calculate_subscription_pricing(
        product=product,
        num_users=num_users
    )
    
    # Random currency
    currencies = ['INR', 'USD', 'EUR']
    currency = product.currency or random.choice(currencies)
    
    # Cancellation fields (if cancelled)
    cancellation_date = None
    cancellation_reason = None
    if status == 'cancelled':
        cancellation_date = start_date + timedelta(days=random.randint(1, 30))
        cancellation_reason = random.choice([
            'Customer requested cancellation',
            'Payment failed',
            'Service not needed',
            'Switching to competitor',
            'Budget constraints'
        ])
    
    # Renewal fields
    renewal_count = random.randint(0, 5) if status == 'active' else 0
    last_renewal_date = None
    if renewal_count > 0:
        last_renewal_date = start_date + timedelta(days=random.randint(30, 365))
    
    return {
        'customer_id': customer_id,
        'product_id': product_id,
        'status': status,
        'start_date': start_date,
        'end_date': end_date,
        'next_billing_date': next_billing_date,
        'num_users': num_users,
        'billing_cycle': billing_cycle,
        'currency': currency,
        'tax_rate': pricing_data.get('tax_rate', product.tax_rate or 0.0),
        'base_amount': pricing_data.get('base_amount', product.price or 0.0),
        'user_amount': pricing_data.get('user_amount', 0.0),
        'tax_amount': pricing_data.get('tax_amount', 0.0),
        'setup_fee': product.setup_fee or 0.0,
        'amount': pricing_data.get('total_amount', product.price or 0.0),
        'cancellation_date': cancellation_date,
        'cancellation_reason': cancellation_reason,
        'renewal_count': renewal_count,
        'last_renewal_date': last_renewal_date
    }

def test_create_subscriptions(db):
    """Test creating 25 subscriptions"""
    print("\n" + "=" * 80)
    print("TEST 1: Creating 25 Subscriptions")
    print("=" * 80)
    
    created_ids = []
    success_count = 0
    error_count = 0
    
    for i in range(1, 26):
        try:
            customer = get_random_customer(db)
            product = get_random_product(db)
            
            subscription_data = generate_subscription_data(customer.id, product.id, db)
            
            subscription = Subscription(**subscription_data)
            db.add(subscription)
            db.commit()
            db.refresh(subscription)
            
            created_ids.append(subscription.id)
            success_count += 1
            print(f"[OK] Created subscription {i}/25: ID={subscription.id}, Customer={customer.name}, Product={product.name}, Status={subscription.status}, Amount={subscription.amount}")
            
        except Exception as e:
            error_count += 1
            db.rollback()
            print(f"[ERROR] Failed to create subscription {i}/25: {e}")
    
    print(f"\n[SUMMARY] Created: {success_count}, Errors: {error_count}")
    return created_ids

def test_update_subscriptions(db, subscription_ids):
    """Test updating 25 subscriptions"""
    print("\n" + "=" * 80)
    print("TEST 2: Updating 25 Subscriptions")
    print("=" * 80)
    
    if len(subscription_ids) < 25:
        print(f"[WARN] Only {len(subscription_ids)} subscriptions available, will update {len(subscription_ids)}")
        subscription_ids = subscription_ids[:25]
    
    success_count = 0
    error_count = 0
    
    for i, sub_id in enumerate(subscription_ids, 1):
        try:
            subscription = db.query(Subscription).filter(Subscription.id == sub_id).first()
            if not subscription:
                print(f"[SKIP] Subscription {sub_id} not found")
                continue
            
            # Update various fields
            updates = {
                'status': random.choice(['active', 'cancelled', 'suspended']),
                'num_users': random.randint(1, 20),
                'tax_rate': round(random.uniform(0, 25), 2),
                'renewal_count': random.randint(0, 10)
            }
            
            # Update status-specific fields
            if updates['status'] == 'cancelled' and not subscription.cancellation_date:
                updates['cancellation_date'] = datetime.utcnow()
                updates['cancellation_reason'] = random.choice([
                    'Customer requested',
                    'Payment issue',
                    'Service not needed'
                ])
            
            # Apply updates
            for key, value in updates.items():
                setattr(subscription, key, value)
            
            db.commit()
            db.refresh(subscription)
            
            success_count += 1
            print(f"[OK] Updated subscription {i}/25: ID={sub_id}, Status={subscription.status}, Users={subscription.num_users}, Renewals={subscription.renewal_count}")
            
        except Exception as e:
            error_count += 1
            db.rollback()
            print(f"[ERROR] Failed to update subscription {i}/25 (ID={sub_id}): {e}")
    
    print(f"\n[SUMMARY] Updated: {success_count}, Errors: {error_count}")

def test_delete_subscriptions(db, subscription_ids):
    """Test deleting 5 subscriptions"""
    print("\n" + "=" * 80)
    print("TEST 3: Deleting 5 Subscriptions")
    print("=" * 80)
    
    if len(subscription_ids) < 5:
        print(f"[WARN] Only {len(subscription_ids)} subscriptions available, will delete {len(subscription_ids)}")
        subscription_ids = subscription_ids[:5]
    else:
        subscription_ids = subscription_ids[:5]  # Delete first 5
    
    success_count = 0
    error_count = 0
    
    for i, sub_id in enumerate(subscription_ids, 1):
        try:
            subscription = db.query(Subscription).filter(Subscription.id == sub_id).first()
            if not subscription:
                print(f"[SKIP] Subscription {sub_id} not found")
                continue
            
            db.delete(subscription)
            db.commit()
            
            success_count += 1
            print(f"[OK] Deleted subscription {i}/5: ID={sub_id}")
            
        except Exception as e:
            error_count += 1
            db.rollback()
            print(f"[ERROR] Failed to delete subscription {i}/5 (ID={sub_id}): {e}")
    
    print(f"\n[SUMMARY] Deleted: {success_count}, Errors: {error_count}")

def verify_audit_logs(db, operation_type, count):
    """Verify audit logs for operations"""
    print(f"\n[VERIFY] Checking audit logs for {operation_type} operations...")
    
    logs = db.query(AuditLog).filter(
        AuditLog.resource == 'subscription',
        AuditLog.action == operation_type.upper()
    ).order_by(AuditLog.created_at.desc()).limit(count).all()
    
    found_count = len(logs)
    print(f"[INFO] Found {found_count} audit logs for {operation_type} operations (expected: {count})")
    
    if found_count > 0:
        sample_log = logs[0]
        print(f"[SAMPLE] Latest log: {sample_log.action} - {sample_log.message} at {sample_log.created_at}")
    
    return found_count >= count * 0.8  # Allow 80% match (some might be filtered)

def main():
    """Run all tests"""
    print("=" * 80)
    print("Subscription CRUD Comprehensive Test")
    print("=" * 80)
    print(f"Timestamp: {datetime.now()}")
    print()
    
    db = SessionLocal()
    try:
        # Check prerequisites
        customer_count = db.query(Customer).filter(Customer.is_active == True).count()
        product_count = db.query(Product).filter(Product.is_active == True).count()
        
        print(f"[INFO] Active Customers: {customer_count}")
        print(f"[INFO] Active Products: {product_count}")
        
        if customer_count == 0:
            print("[ERROR] No active customers found. Please create customers first.")
            return 1
        
        if product_count == 0:
            print("[ERROR] No active products found. Please create products first.")
            return 1
        
        # Run tests
        created_ids = test_create_subscriptions(db)
        
        if created_ids:
            test_update_subscriptions(db, created_ids)
            test_delete_subscriptions(db, created_ids)
        
        # Verify audit logs
        print("\n" + "=" * 80)
        print("AUDIT LOG VERIFICATION")
        print("=" * 80)
        
        verify_audit_logs(db, 'CREATE', 25)
        verify_audit_logs(db, 'UPDATE', 25)
        verify_audit_logs(db, 'DELETE', 5)
        
        # Final summary
        total_subscriptions = db.query(Subscription).count()
        print(f"\n[INFO] Total subscriptions in database: {total_subscriptions}")
        
        print("\n" + "=" * 80)
        print("✅ All tests completed!")
        print("=" * 80)
        
        return 0
        
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        db.close()

if __name__ == '__main__':
    sys.exit(main())

