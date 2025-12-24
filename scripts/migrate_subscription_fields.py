#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Database Migration Script: Add Enhanced Fields to Subscriptions Table

This script adds new fields for subscription management:
1. num_users (Integer, default=1) - Number of users/seats
2. billing_cycle (String) - Billing cycle at subscription level
3. currency (String, default='INR') - Currency at subscription level
4. tax_rate (Float, default=0.0) - Tax rate at subscription level
5. base_amount (Float) - Base price from product
6. user_amount (Float, default=0.0) - Additional amount for users
7. tax_amount (Float, default=0.0) - Calculated tax amount
8. setup_fee (Float, default=0.0) - Setup fee
9. cancellation_date (DateTime, nullable) - Cancellation date
10. cancellation_reason (String, nullable) - Cancellation reason
11. renewal_count (Integer, default=0) - Number of renewals
12. last_renewal_date (DateTime, nullable) - Last renewal date

Usage:
    python scripts/migrate_subscription_fields.py
"""

import sys
import os
from pathlib import Path

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Add parent directory to path to import app modules
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.database import engine, get_db
from sqlalchemy import text, inspect

def check_column_exists(conn, table_name, column_name):
    """Check if a column exists in the table."""
    inspector = inspect(engine)
    columns = [col['name'] for col in inspector.get_columns(table_name)]
    return column_name in columns

def migrate_subscription_fields():
    """Add new fields to subscriptions table."""
    print("=" * 60)
    print("Subscription Fields Migration Script")
    print("=" * 60)
    
    try:
        with engine.connect() as conn:
            # Check if subscriptions table exists
            inspector = inspect(engine)
            if 'subscriptions' not in inspector.get_table_names():
                print("[ERROR] 'subscriptions' table does not exist!")
                print("   Please run 'python scripts/init_database.py' first.")
                return False
            
            print("\n[OK] Subscriptions table exists. Checking columns...")
            
            # List of new columns to add
            new_columns = [
                {
                    'name': 'num_users',
                    'type': 'INTEGER',
                    'nullable': True,
                    'default': '1'
                },
                {
                    'name': 'billing_cycle',
                    'type': 'VARCHAR(20)',
                    'nullable': True,
                    'default': None
                },
                {
                    'name': 'currency',
                    'type': 'VARCHAR(3)',
                    'nullable': True,
                    'default': "'INR'"
                },
                {
                    'name': 'tax_rate',
                    'type': 'FLOAT',
                    'nullable': True,
                    'default': '0.0'
                },
                {
                    'name': 'base_amount',
                    'type': 'FLOAT',
                    'nullable': True,
                    'default': None
                },
                {
                    'name': 'user_amount',
                    'type': 'FLOAT',
                    'nullable': True,
                    'default': '0.0'
                },
                {
                    'name': 'tax_amount',
                    'type': 'FLOAT',
                    'nullable': True,
                    'default': '0.0'
                },
                {
                    'name': 'setup_fee',
                    'type': 'FLOAT',
                    'nullable': True,
                    'default': '0.0'
                },
                {
                    'name': 'cancellation_date',
                    'type': 'DATETIME',
                    'nullable': True,
                    'default': None
                },
                {
                    'name': 'cancellation_reason',
                    'type': 'VARCHAR(255)',
                    'nullable': True,
                    'default': None
                },
                {
                    'name': 'renewal_count',
                    'type': 'INTEGER',
                    'nullable': True,
                    'default': '0'
                },
                {
                    'name': 'last_renewal_date',
                    'type': 'DATETIME',
                    'nullable': True,
                    'default': None
                }
            ]
            
            added_count = 0
            skipped_count = 0
            
            for col in new_columns:
                col_name = col['name']
                
                # Check if column already exists
                if check_column_exists(conn, 'subscriptions', col_name):
                    print(f"[SKIP] Column '{col_name}' already exists. Skipping...")
                    skipped_count += 1
                    continue
                
                # Build ALTER TABLE statement
                alter_sql = f"ALTER TABLE subscriptions ADD COLUMN {col_name} {col['type']}"
                
                # Add default value if specified
                if col['default'] is not None:
                    alter_sql += f" DEFAULT {col['default']}"
                
                try:
                    conn.execute(text(alter_sql))
                    conn.commit()
                    print(f"[OK] Added column '{col_name}' ({col['type']})")
                    added_count += 1
                except Exception as e:
                    print(f"[ERROR] Error adding column '{col_name}': {e}")
                    conn.rollback()
                    return False
            
            print("\n" + "=" * 60)
            print(f"Migration Summary:")
            print(f"  [OK] Added: {added_count} columns")
            print(f"  [SKIP] Skipped: {skipped_count} columns (already exist)")
            print("=" * 60)
            
            # Verify all columns exist
            print("\n[VERIFY] Verifying migration...")
            inspector = inspect(engine)
            columns = [col['name'] for col in inspector.get_columns('subscriptions')]
            
            missing = []
            for col in new_columns:
                if col['name'] not in columns:
                    missing.append(col['name'])
            
            if missing:
                print(f"[WARN] Some columns are missing: {', '.join(missing)}")
                return False
            else:
                print("[OK] All columns verified successfully!")
                print(f"\n[INFO] Total columns in 'subscriptions' table: {len(columns)}")
                return True
                
    except Exception as e:
        print(f"\n[ERROR] Migration failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = migrate_subscription_fields()
    sys.exit(0 if success else 1)

