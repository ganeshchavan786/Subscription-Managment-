#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Debug Script for Subscription 500 Error

This script helps debug the 500 Internal Server Error on /api/subscriptions/
It checks:
1. Database schema (columns exist)
2. Subscription model attributes
3. Query execution
4. Serialization to Pydantic schema
5. Detailed error messages

Usage:
    python scripts/debug_subscription_error.py
"""

import sys
import os
from pathlib import Path

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy import inspect, text
from app.database import engine, SessionLocal
from app.models.subscription import Subscription
from app.schemas.subscription import SubscriptionResponse
import traceback

def check_database_schema():
    """Check if all required columns exist in subscriptions table"""
    print("=" * 80)
    print("STEP 1: Checking Database Schema")
    print("=" * 80)
    
    try:
        inspector = inspect(engine)
        
        # Check if table exists
        if 'subscriptions' not in inspector.get_table_names():
            print("[ERROR] 'subscriptions' table does not exist!")
            return False
        
        print("[OK] 'subscriptions' table exists")
        
        # Get all columns
        columns = [col['name'] for col in inspector.get_columns('subscriptions')]
        print(f"[INFO] Total columns: {len(columns)}")
        print(f"[INFO] Columns: {', '.join(columns)}")
        
        # Check required columns
        required_cols = [
            'id', 'customer_id', 'product_id', 'status', 'start_date', 
            'end_date', 'next_billing_date', 'amount', 'created_at', 'updated_at',
            'num_users', 'billing_cycle', 'currency', 'tax_rate', 
            'base_amount', 'user_amount', 'tax_amount', 'setup_fee',
            'cancellation_date', 'cancellation_reason', 'renewal_count', 'last_renewal_date'
        ]
        
        missing = [c for c in required_cols if c not in columns]
        if missing:
            print(f"\n[WARN] Missing columns: {', '.join(missing)}")
            print("[INFO] These columns should be added via migration")
        else:
            print("\n[OK] All required columns exist!")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Error checking schema: {e}")
        traceback.print_exc()
        return False

def test_direct_query():
    """Test direct SQL query to subscriptions table"""
    print("\n" + "=" * 80)
    print("STEP 2: Testing Direct SQL Query")
    print("=" * 80)
    
    db = SessionLocal()
    try:
        # Try to query with raw SQL
        result = db.execute(text("SELECT COUNT(*) as count FROM subscriptions"))
        count = result.scalar()
        print(f"[OK] Direct SQL query successful. Subscription count: {count}")
        
        if count > 0:
            # Try to get first subscription
            result = db.execute(text("SELECT * FROM subscriptions LIMIT 1"))
            row = result.fetchone()
            if row:
                print(f"[OK] Successfully fetched subscription row")
                print(f"[INFO] Row keys: {row.keys() if hasattr(row, 'keys') else 'N/A'}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Direct SQL query failed: {e}")
        traceback.print_exc()
        return False
    finally:
        db.close()

def test_orm_query():
    """Test ORM query using SQLAlchemy"""
    print("\n" + "=" * 80)
    print("STEP 3: Testing ORM Query")
    print("=" * 80)
    
    db = SessionLocal()
    try:
        # Try to query using ORM
        subscriptions = db.query(Subscription).limit(5).all()
        print(f"[OK] ORM query successful. Found {len(subscriptions)} subscriptions")
        
        if subscriptions:
            sub = subscriptions[0]
            print(f"\n[INFO] First subscription ID: {sub.id}")
            print(f"[INFO] Customer ID: {sub.customer_id}")
            print(f"[INFO] Product ID: {sub.product_id}")
            print(f"[INFO] Status: {sub.status}")
            print(f"[INFO] Amount: {sub.amount}")
            
            # Test new fields
            print("\n[INFO] Testing new fields:")
            try:
                print(f"  num_users: {sub.num_users}")
            except AttributeError as e:
                print(f"  [ERROR] num_users: {e}")
            
            try:
                print(f"  billing_cycle: {sub.billing_cycle}")
            except AttributeError as e:
                print(f"  [ERROR] billing_cycle: {e}")
            
            try:
                print(f"  currency: {sub.currency}")
            except AttributeError as e:
                print(f"  [ERROR] currency: {e}")
            
            try:
                print(f"  tax_rate: {sub.tax_rate}")
            except AttributeError as e:
                print(f"  [ERROR] tax_rate: {e}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] ORM query failed: {e}")
        traceback.print_exc()
        return False
    finally:
        db.close()

def test_serialization():
    """Test serialization to Pydantic schema"""
    print("\n" + "=" * 80)
    print("STEP 4: Testing Pydantic Serialization")
    print("=" * 80)
    
    db = SessionLocal()
    try:
        subscriptions = db.query(Subscription).limit(3).all()
        
        if not subscriptions:
            print("[WARN] No subscriptions found to test serialization")
            return True
        
        print(f"[INFO] Testing serialization of {len(subscriptions)} subscriptions")
        
        for i, sub in enumerate(subscriptions, 1):
            print(f"\n[TEST] Subscription {i} (ID: {sub.id}):")
            try:
                # Helper function to safely get attribute
                def safe_get(attr_name, default=None):
                    try:
                        return getattr(sub, attr_name, default)
                    except (AttributeError, KeyError):
                        return default
                
                # Build dict manually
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
                
                # Try to create SubscriptionResponse
                response = SubscriptionResponse(**sub_dict)
                print(f"  [OK] Serialization successful!")
                print(f"  [INFO] Status: {response.status}, Amount: {response.amount}, Users: {response.num_users}")
                
            except Exception as e:
                print(f"  [ERROR] Serialization failed: {e}")
                traceback.print_exc()
                return False
        
        print("\n[OK] All subscriptions serialized successfully!")
        return True
        
    except Exception as e:
        print(f"[ERROR] Serialization test failed: {e}")
        traceback.print_exc()
        return False
    finally:
        db.close()

def test_model_attributes():
    """Test Subscription model attributes"""
    print("\n" + "=" * 80)
    print("STEP 5: Testing Subscription Model Attributes")
    print("=" * 80)
    
    try:
        from app.models.subscription import Subscription
        
        # Check if model has all expected attributes
        expected_attrs = [
            'id', 'customer_id', 'product_id', 'status', 'start_date',
            'end_date', 'next_billing_date', 'amount', 'created_at', 'updated_at',
            'num_users', 'billing_cycle', 'currency', 'tax_rate',
            'base_amount', 'user_amount', 'tax_amount', 'setup_fee',
            'cancellation_date', 'cancellation_reason', 'renewal_count', 'last_renewal_date'
        ]
        
        print("[INFO] Checking Subscription model attributes:")
        missing_attrs = []
        for attr in expected_attrs:
            if hasattr(Subscription, attr):
                print(f"  [OK] {attr}")
            else:
                print(f"  [MISSING] {attr}")
                missing_attrs.append(attr)
        
        if missing_attrs:
            print(f"\n[WARN] Missing attributes in model: {', '.join(missing_attrs)}")
            print("[INFO] These should be defined in app/models/subscription.py")
            return False
        else:
            print("\n[OK] All expected attributes exist in model!")
            return True
            
    except Exception as e:
        print(f"[ERROR] Error checking model: {e}")
        traceback.print_exc()
        return False

def main():
    """Run all debug tests"""
    print("=" * 80)
    print("Subscription 500 Error Debug Script")
    print("=" * 80)
    print(f"Timestamp: {__import__('datetime').datetime.now()}")
    print()
    
    results = []
    
    # Run all tests
    results.append(("Database Schema", check_database_schema()))
    results.append(("Direct SQL Query", test_direct_query()))
    results.append(("ORM Query", test_orm_query()))
    results.append(("Model Attributes", test_model_attributes()))
    results.append(("Pydantic Serialization", test_serialization()))
    
    # Summary
    print("\n" + "=" * 80)
    print("DEBUG SUMMARY")
    print("=" * 80)
    
    for test_name, result in results:
        status = "[OK]" if result else "[FAILED]"
        print(f"{status} {test_name}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n[OK] All tests passed! The issue might be:")
        print("  1. Server needs restart to clear SQLAlchemy schema cache")
        print("  2. Check server logs for specific error messages")
        print("  3. Verify authentication/authorization is working")
    else:
        print("\n[ERROR] Some tests failed. Check the errors above.")
        print("\n[RECOMMENDATION]")
        print("  1. Run migration: python scripts/migrate_subscription_fields.py")
        print("  2. Restart server to clear schema cache")
        print("  3. Check app/models/subscription.py has all fields")
    
    print("=" * 80)
    
    return 0 if all_passed else 1

if __name__ == '__main__':
    sys.exit(main())

