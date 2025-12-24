"""
Database Migration Script: Add High Priority Fields to Customers Table

This script adds 10 new high priority fields to the existing customers table:
1. company_name
2. contact_person
3. city
4. state
5. pincode
6. customer_type
7. gst_number
8. alternate_email
9. alternate_phone
10. customer_tier

Run this script after updating the Customer model.
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy import text
from app.database import engine, SessionLocal
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def migrate_customer_fields():
    """Add new columns to customers table"""
    
    db = SessionLocal()
    try:
        # Check if using SQLite
        database_url = str(engine.url)
        is_sqlite = 'sqlite' in database_url.lower()
        
        logger.info(f"Database: {database_url}")
        logger.info(f"SQLite: {is_sqlite}")
        
        # SQLite doesn't support ALTER TABLE ADD COLUMN IF NOT EXISTS directly
        # So we'll check if column exists first
        if is_sqlite:
            # Get existing columns
            result = db.execute(text("PRAGMA table_info(customers)"))
            existing_columns = [row[1] for row in result]
            logger.info(f"Existing columns: {existing_columns}")
            
            new_fields = [
                ('company_name', 'VARCHAR(100)'),
                ('contact_person', 'VARCHAR(100)'),
                ('city', 'VARCHAR(50)'),
                ('state', 'VARCHAR(50)'),
                ('pincode', 'VARCHAR(10)'),
                ('customer_type', 'VARCHAR(20) DEFAULT "Individual"'),
                ('gst_number', 'VARCHAR(15)'),
                ('alternate_email', 'VARCHAR(100)'),
                ('alternate_phone', 'VARCHAR(20)'),
                ('customer_tier', 'VARCHAR(20) DEFAULT "Standard"')
            ]
            
            for field_name, field_type in new_fields:
                if field_name not in existing_columns:
                    try:
                        db.execute(text(f'ALTER TABLE customers ADD COLUMN {field_name} {field_type}'))
                        logger.info(f"✅ Added column: {field_name}")
                    except Exception as e:
                        logger.warning(f"⚠️ Column {field_name} might already exist: {e}")
                else:
                    logger.info(f"⏭️ Column {field_name} already exists, skipping")
            
            db.commit()
            logger.info("✅ Migration completed successfully!")
            
        else:
            # For PostgreSQL/MySQL, use IF NOT EXISTS syntax
            logger.info("Using PostgreSQL/MySQL migration syntax")
            migrations = [
                "ALTER TABLE customers ADD COLUMN IF NOT EXISTS company_name VARCHAR(100)",
                "ALTER TABLE customers ADD COLUMN IF NOT EXISTS contact_person VARCHAR(100)",
                "ALTER TABLE customers ADD COLUMN IF NOT EXISTS city VARCHAR(50)",
                "ALTER TABLE customers ADD COLUMN IF NOT EXISTS state VARCHAR(50)",
                "ALTER TABLE customers ADD COLUMN IF NOT EXISTS pincode VARCHAR(10)",
                "ALTER TABLE customers ADD COLUMN IF NOT EXISTS customer_type VARCHAR(20) DEFAULT 'Individual'",
                "ALTER TABLE customers ADD COLUMN IF NOT EXISTS gst_number VARCHAR(15)",
                "ALTER TABLE customers ADD COLUMN IF NOT EXISTS alternate_email VARCHAR(100)",
                "ALTER TABLE customers ADD COLUMN IF NOT EXISTS alternate_phone VARCHAR(20)",
                "ALTER TABLE customers ADD COLUMN IF NOT EXISTS customer_tier VARCHAR(20) DEFAULT 'Standard'"
            ]
            
            for migration in migrations:
                try:
                    db.execute(text(migration))
                    logger.info(f"✅ Executed: {migration[:50]}...")
                except Exception as e:
                    logger.warning(f"⚠️ Migration might have failed: {e}")
            
            db.commit()
            logger.info("✅ Migration completed successfully!")
        
        # Verify migration
        logger.info("\n📊 Verifying migration...")
        if is_sqlite:
            result = db.execute(text("PRAGMA table_info(customers)"))
            columns = [row[1] for row in result]
        else:
            result = db.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'customers'
            """))
            columns = [row[0] for row in result]
        
        logger.info(f"Total columns in customers table: {len(columns)}")
        logger.info(f"Columns: {', '.join(columns)}")
        
        # Check for new fields
        new_field_names = [
            'company_name', 'contact_person', 'city', 'state', 'pincode',
            'customer_type', 'gst_number', 'alternate_email', 'alternate_phone', 'customer_tier'
        ]
        
        missing_fields = [field for field in new_field_names if field not in columns]
        if missing_fields:
            logger.error(f"❌ Missing fields: {missing_fields}")
            return False
        else:
            logger.info("✅ All new fields are present!")
            return True
            
    except Exception as e:
        logger.error(f"❌ Migration failed: {e}")
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    logger.info("🚀 Starting Customer Fields Migration...")
    logger.info("=" * 60)
    
    success = migrate_customer_fields()
    
    logger.info("=" * 60)
    if success:
        logger.info("✅ Migration completed successfully!")
        sys.exit(0)
    else:
        logger.error("❌ Migration failed!")
        sys.exit(1)

