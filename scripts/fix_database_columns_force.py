"""
Force Add Columns to Customers Table
This script will add columns even if they might exist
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

def force_add_columns():
    """Force add columns to customers table"""
    
    db = SessionLocal()
    try:
        database_url = str(engine.url)
        is_sqlite = 'sqlite' in database_url.lower()
        
        logger.info(f"Database: {database_url}")
        logger.info(f"SQLite: {is_sqlite}")
        
        if not is_sqlite:
            logger.error("This script only works with SQLite")
            return False
        
        # Get existing columns
        result = db.execute(text("PRAGMA table_info(customers)"))
        existing_columns = [row[1] for row in result]
        logger.info(f"Existing columns ({len(existing_columns)}): {existing_columns}")
        
        new_fields = [
            ('company_name', 'VARCHAR(100)'),
            ('contact_person', 'VARCHAR(100)'),
            ('city', 'VARCHAR(50)'),
            ('state', 'VARCHAR(50)'),
            ('pincode', 'VARCHAR(10)'),
            ('customer_type', 'VARCHAR(20)'),
            ('gst_number', 'VARCHAR(15)'),
            ('alternate_email', 'VARCHAR(100)'),
            ('alternate_phone', 'VARCHAR(20)'),
            ('customer_tier', 'VARCHAR(20)')
        ]
        
        added_count = 0
        for field_name, field_type in new_fields:
            if field_name not in existing_columns:
                try:
                    # For SQLite, we can't use DEFAULT in ALTER TABLE ADD COLUMN easily
                    # So we add without default, then update existing rows
                    db.execute(text(f'ALTER TABLE customers ADD COLUMN {field_name} {field_type}'))
                    logger.info(f"✅ Added column: {field_name}")
                    added_count += 1
                    
                    # Set default values for existing rows
                    if field_name == 'customer_type':
                        db.execute(text("UPDATE customers SET customer_type = 'Individual' WHERE customer_type IS NULL"))
                    elif field_name == 'customer_tier':
                        db.execute(text("UPDATE customers SET customer_tier = 'Standard' WHERE customer_tier IS NULL"))
                except Exception as e:
                    logger.error(f"❌ Failed to add column {field_name}: {e}")
            else:
                logger.info(f"⏭️ Column {field_name} already exists")
        
        db.commit()
        logger.info(f"✅ Migration completed! Added {added_count} new columns")
        
        # Verify
        result = db.execute(text("PRAGMA table_info(customers)"))
        columns = [row[1] for row in result]
        logger.info(f"📊 Total columns now: {len(columns)}")
        logger.info(f"Columns: {', '.join(columns)}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    logger.info("🚀 Force Adding Customer Fields...")
    logger.info("=" * 60)
    
    success = force_add_columns()
    
    logger.info("=" * 60)
    if success:
        logger.info("✅ Migration completed successfully!")
        sys.exit(0)
    else:
        logger.error("❌ Migration failed!")
        sys.exit(1)

