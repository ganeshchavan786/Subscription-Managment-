#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Database Migration Script: Add High Priority Fields to Products Table

This script adds 10 new high-priority fields to the products table:
1. product_code (String, unique, indexed)
2. category (String)
3. product_type (String, default='Subscription')
4. trial_period_days (Integer, default=0)
5. setup_fee (Float, default=0.0)
6. currency (String, default='INR')
7. tax_rate (Float, default=0.0)
8. min_subscription_period (Integer, default=1)
9. max_subscription_period (Integer, nullable)
10. auto_renewal (Boolean, default=True)

Usage:
    python scripts/migrate_product_fields.py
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

def migrate_product_fields():
    """Add new high-priority fields to products table."""
    print("=" * 60)
    print("Product Fields Migration Script")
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
                    'name': 'product_code',
                    'type': 'VARCHAR(50)',
                    'nullable': True,
                    'unique': True,
                    'index': True,
                    'default': None
                },
                {
                    'name': 'category',
                    'type': 'VARCHAR(50)',
                    'nullable': True,
                    'unique': False,
                    'index': False,
                    'default': None
                },
                {
                    'name': 'product_type',
                    'type': 'VARCHAR(30)',
                    'nullable': True,
                    'unique': False,
                    'index': False,
                    'default': "'Subscription'"
                },
                {
                    'name': 'trial_period_days',
                    'type': 'INTEGER',
                    'nullable': True,
                    'unique': False,
                    'index': False,
                    'default': '0'
                },
                {
                    'name': 'setup_fee',
                    'type': 'FLOAT',
                    'nullable': True,
                    'unique': False,
                    'index': False,
                    'default': '0.0'
                },
                {
                    'name': 'currency',
                    'type': 'VARCHAR(3)',
                    'nullable': True,
                    'unique': False,
                    'index': False,
                    'default': "'INR'"
                },
                {
                    'name': 'tax_rate',
                    'type': 'FLOAT',
                    'nullable': True,
                    'unique': False,
                    'index': False,
                    'default': '0.0'
                },
                {
                    'name': 'min_subscription_period',
                    'type': 'INTEGER',
                    'nullable': True,
                    'unique': False,
                    'index': False,
                    'default': '1'
                },
                {
                    'name': 'max_subscription_period',
                    'type': 'INTEGER',
                    'nullable': True,
                    'unique': False,
                    'index': False,
                    'default': None
                },
                {
                    'name': 'auto_renewal',
                    'type': 'BOOLEAN',
                    'nullable': True,
                    'unique': False,
                    'index': False,
                    'default': '1'  # True in SQLite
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
                
                # SQLite doesn't support NOT NULL in ALTER TABLE ADD COLUMN without default
                # So we'll make them nullable and handle defaults in application code
                
                try:
                    conn.execute(text(alter_sql))
                    conn.commit()
                    print(f"[OK] Added column '{col_name}' ({col['type']})")
                    added_count += 1
                    
                    # Create index if needed
                    if col.get('index', False):
                        index_name = f"idx_products_{col_name}"
                        try:
                            conn.execute(text(f"CREATE INDEX IF NOT EXISTS {index_name} ON products({col_name})"))
                            conn.commit()
                            print(f"   [INDEX] Created index '{index_name}'")
                        except Exception as idx_error:
                            print(f"   [WARN] Could not create index: {idx_error}")
                    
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
                return True
                
    except Exception as e:
        print(f"\n[ERROR] Migration failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = migrate_product_fields()
    sys.exit(0 if success else 1)

