#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Database Migration Script: Add User/Seat Management Fields to Products Table

This script adds 4 new fields for user/seat management:
1. max_users (Integer, nullable) - Maximum users/seats allowed
2. pricing_model (String, default='fixed') - fixed, per_user, tiered
3. price_per_user (Float, nullable) - Price per additional user
4. base_users (Integer, default=1) - Base users included in fixed price

Also updates billing_cycle to support 'semi-annual' (6-monthly).

Usage:
    python scripts/migrate_product_user_fields.py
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

def migrate_product_user_fields():
    """Add new user/seat management fields to products table."""
    print("=" * 60)
    print("Product User/Seat Management Fields Migration Script")
    print("=" * 60)
    
    try:
        with engine.connect() as conn:
            # Check if products table exists
            inspector = inspect(engine)
            if 'products' not in inspector.get_table_names():
                print("[ERROR] 'products' table does not exist!")
                print("   Please run 'python scripts/init_database.py' first.")
                return False
            
            print("\n[OK] Products table exists. Checking columns...")
            
            # List of new columns to add
            new_columns = [
                {
                    'name': 'max_users',
                    'type': 'INTEGER',
                    'nullable': True,
                    'default': None
                },
                {
                    'name': 'pricing_model',
                    'type': 'VARCHAR(20)',
                    'nullable': True,
                    'default': "'fixed'"
                },
                {
                    'name': 'price_per_user',
                    'type': 'FLOAT',
                    'nullable': True,
                    'default': None
                },
                {
                    'name': 'base_users',
                    'type': 'INTEGER',
                    'nullable': True,
                    'default': '1'
                }
            ]
            
            added_count = 0
            skipped_count = 0
            
            for col in new_columns:
                col_name = col['name']
                
                # Check if column already exists
                if check_column_exists(conn, 'products', col_name):
                    print(f"[SKIP] Column '{col_name}' already exists. Skipping...")
                    skipped_count += 1
                    continue
                
                # Build ALTER TABLE statement
                alter_sql = f"ALTER TABLE products ADD COLUMN {col_name} {col['type']}"
                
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
            columns = [col['name'] for col in inspector.get_columns('products')]
            
            missing = []
            for col in new_columns:
                if col['name'] not in columns:
                    missing.append(col['name'])
            
            if missing:
                print(f"[WARN] Some columns are missing: {', '.join(missing)}")
                return False
            else:
                print("[OK] All columns verified successfully!")
                print(f"\n[INFO] Total columns in 'products' table: {len(columns)}")
                print("\n[INFO] Billing cycle 'semi-annual' is now supported in schemas.")
                print("[INFO] Update your products to use 'semi-annual' for 6-month billing.")
                return True
                
    except Exception as e:
        print(f"\n[ERROR] Migration failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = migrate_product_user_fields()
    sys.exit(0 if success else 1)

