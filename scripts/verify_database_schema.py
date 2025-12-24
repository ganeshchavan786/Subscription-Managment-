"""
Verify Database Schema - Check if all customer columns exist
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy import inspect, text
from app.database import engine, SessionLocal
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def verify_schema():
    """Verify customer table schema"""
    
    db = SessionLocal()
    try:
        inspector = inspect(engine)
        
        # Check if customers table exists
        if 'customers' not in inspector.get_table_names():
            logger.error("❌ Customers table does not exist!")
            return False
        
        # Get columns
        columns = inspector.get_columns('customers')
        column_names = [col['name'] for col in columns]
        
        logger.info(f"📊 Total columns in customers table: {len(column_names)}")
        logger.info(f"Columns: {', '.join(column_names)}")
        
        # Check for required new fields
        required_fields = [
            'company_name', 'contact_person', 'city', 'state', 'pincode',
            'customer_type', 'gst_number', 'alternate_email', 'alternate_phone', 'customer_tier'
        ]
        
        missing_fields = [f for f in required_fields if f not in column_names]
        
        if missing_fields:
            logger.error(f"❌ Missing fields: {', '.join(missing_fields)}")
            return False
        else:
            logger.info("✅ All required fields are present!")
            
        # Test query
        logger.info("\n🧪 Testing query...")
        try:
            result = db.execute(text("SELECT id, name, company_name, customer_type FROM customers LIMIT 1"))
            row = result.fetchone()
            if row:
                logger.info(f"✅ Query successful! Sample data: {row}")
            else:
                logger.info("✅ Query successful! (No data in table)")
            return True
        except Exception as e:
            logger.error(f"❌ Query failed: {e}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Schema verification failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    logger.info("🔍 Verifying Database Schema...")
    logger.info("=" * 60)
    
    success = verify_schema()
    
    logger.info("=" * 60)
    if success:
        logger.info("✅ Schema verification passed!")
        sys.exit(0)
    else:
        logger.error("❌ Schema verification failed!")
        sys.exit(1)

