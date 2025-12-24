"""
Initialize Database - Creates all tables with latest schema
Run this if tables don't exist or need to be updated
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.database import init_db, engine, Base
from app.models.customer import Customer  # Import to register with Base
from app.models.user import User
from app.models.product import Product
from app.models.subscription import Subscription
from sqlalchemy import inspect
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_table_exists(table_name):
    """Check if table exists"""
    inspector = inspect(engine)
    return table_name in inspector.get_table_names()

def main():
    logger.info("🚀 Initializing Database...")
    logger.info("=" * 60)
    
    try:
        # Check if customers table exists
        if check_table_exists('customers'):
            logger.info("✅ Customers table already exists")
            logger.info("⚠️  Note: If you need to add new columns, run migrate_customer_fields.py")
        else:
            logger.info("📝 Customers table does not exist, will be created")
        
        # Initialize database (creates all tables)
        init_db()
        logger.info("✅ Database initialization completed!")
        
        # Verify customers table
        if check_table_exists('customers'):
            logger.info("✅ Customers table verified")
            
            # Check columns
            inspector = inspect(engine)
            columns = [col['name'] for col in inspector.get_columns('customers')]
            logger.info(f"📊 Customers table has {len(columns)} columns")
            logger.info(f"Columns: {', '.join(columns)}")
            
            # Check for new fields
            new_fields = [
                'company_name', 'contact_person', 'city', 'state', 'pincode',
                'customer_type', 'gst_number', 'alternate_email', 'alternate_phone', 'customer_tier'
            ]
            
            missing = [f for f in new_fields if f not in columns]
            if missing:
                logger.warning(f"⚠️  Missing fields: {', '.join(missing)}")
                logger.info("💡 Run migrate_customer_fields.py to add missing columns")
            else:
                logger.info("✅ All new fields are present!")
        else:
            logger.error("❌ Customers table was not created!")
            return False
            
        logger.info("=" * 60)
        logger.info("✅ Database ready!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

