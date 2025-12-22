"""
Script to check CRUD operations, database records, and audit logs
"""
import sys
import os
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models.customer import Customer
from app.models.audit_trail import AuditTrail
from app.models.log import Log
from sqlalchemy import desc
from datetime import datetime

def check_database():
    """Check customers in database"""
    db = SessionLocal()
    try:
        print("=" * 80)
        print("📊 DATABASE CHECK - CUSTOMERS")
        print("=" * 80)
        
        customers = db.query(Customer).order_by(desc(Customer.id)).all()
        
        if not customers:
            print("❌ No customers found in database")
        else:
            print(f"\n✅ Total Customers: {len(customers)}\n")
            print(f"{'ID':<5} {'Name':<30} {'Email':<35} {'Phone':<15} {'Active':<8} {'Created At'}")
            print("-" * 120)
            
            for customer in customers:
                created = customer.created_at.strftime("%Y-%m-%d %H:%M:%S") if customer.created_at else "N/A"
                print(f"{customer.id:<5} {customer.name[:28]:<30} {customer.email[:33]:<35} {str(customer.phone or 'N/A')[:13]:<15} {str(customer.is_active):<8} {created}")
        
        return customers
    finally:
        db.close()

def check_audit_trails():
    """Check audit trails for customer operations"""
    db = SessionLocal()
    try:
        print("\n" + "=" * 80)
        print("🔍 AUDIT TRAIL CHECK - CUSTOMER OPERATIONS")
        print("=" * 80)
        
        # Get all customer-related audit trails
        audit_trails = db.query(AuditTrail).filter(
            AuditTrail.resource_type == "Customer"
        ).order_by(desc(AuditTrail.timestamp)).limit(20).all()
        
        if not audit_trails:
            print("❌ No audit trails found for customers")
        else:
            print(f"\n✅ Found {len(audit_trails)} recent customer audit trails\n")
            print(f"{'ID':<5} {'Action':<10} {'Customer ID':<12} {'User Email':<30} {'Timestamp':<20} {'Status':<10}")
            print("-" * 100)
            
            for audit in audit_trails:
                timestamp = audit.timestamp.strftime("%Y-%m-%d %H:%M:%S") if audit.timestamp else "N/A"
                user_email = audit.user_email or "System"
                print(f"{audit.id:<5} {audit.action:<10} {str(audit.resource_id or 'N/A'):<12} {user_email[:28]:<30} {timestamp:<20} {audit.status:<10}")
            
            # Show details for recent operations
            print("\n" + "=" * 80)
            print("📝 DETAILED AUDIT TRAIL (Last 5 Operations)")
            print("=" * 80)
            
            for audit in audit_trails[:5]:
                print(f"\n🔹 Audit ID: {audit.id}")
                print(f"   Action: {audit.action}")
                print(f"   Customer ID: {audit.resource_id}")
                print(f"   User: {audit.user_email or 'System'} (ID: {audit.user_id})")
                print(f"   Timestamp: {audit.timestamp}")
                print(f"   Status: {audit.status}")
                print(f"   Message: {audit.message}")
                print(f"   IP Address: {audit.ip_address}")
                
                if audit.old_values:
                    print(f"   Old Values: {audit.old_values}")
                if audit.new_values:
                    print(f"   New Values: {audit.new_values}")
                if audit.details:
                    print(f"   Details: {audit.details}")
                print("-" * 80)
        
        return audit_trails
    finally:
        db.close()

def check_logs():
    """Check activity logs for customer operations"""
    db = SessionLocal()
    try:
        print("\n" + "=" * 80)
        print("📋 ACTIVITY LOGS CHECK - CUSTOMER OPERATIONS")
        print("=" * 80)
        
        # Get customer-related logs
        logs = db.query(Log).filter(
            Log.category == "User Activity",
            Log.action.in_(["Customer Created", "Customer Updated", "Customer Deleted"])
        ).order_by(desc(Log.timestamp)).limit(20).all()
        
        if not logs:
            print("❌ No activity logs found for customers")
        else:
            print(f"\n✅ Found {len(logs)} recent customer activity logs\n")
            print(f"{'ID':<5} {'Action':<20} {'Level':<8} {'User Email':<30} {'Timestamp':<20} {'Status':<10}")
            print("-" * 100)
            
            for log in logs:
                timestamp = log.timestamp.strftime("%Y-%m-%d %H:%M:%S") if log.timestamp else "N/A"
                user_email = log.user_email or "System"
                print(f"{log.id:<5} {log.action:<20} {log.level:<8} {user_email[:28]:<30} {timestamp:<20} {log.status:<10}")
            
            # Show details for recent operations
            print("\n" + "=" * 80)
            print("📝 DETAILED ACTIVITY LOGS (Last 5 Operations)")
            print("=" * 80)
            
            for log in logs[:5]:
                print(f"\n🔹 Log ID: {log.id}")
                print(f"   Action: {log.action}")
                print(f"   Level: {log.level}")
                print(f"   User: {log.user_email or 'System'} (ID: {log.user_id})")
                print(f"   Timestamp: {log.timestamp}")
                print(f"   Status: {log.status}")
                print(f"   Message: {log.message}")
                print(f"   IP Address: {log.ip_address}")
                if log.details:
                    print(f"   Details: {log.details}")
                print("-" * 80)
        
        return logs
    finally:
        db.close()

def check_crud_summary():
    """Summary of CRUD operations"""
    db = SessionLocal()
    try:
        print("\n" + "=" * 80)
        print("📊 CRUD OPERATIONS SUMMARY")
        print("=" * 80)
        
        # Count customers
        total_customers = db.query(Customer).count()
        active_customers = db.query(Customer).filter(Customer.is_active == True).count()
        
        # Count audit trails by action
        create_count = db.query(AuditTrail).filter(
            AuditTrail.resource_type == "Customer",
            AuditTrail.action == "CREATE"
        ).count()
        
        update_count = db.query(AuditTrail).filter(
            AuditTrail.resource_type == "Customer",
            AuditTrail.action == "UPDATE"
        ).count()
        
        delete_count = db.query(AuditTrail).filter(
            AuditTrail.resource_type == "Customer",
            AuditTrail.action == "DELETE"
        ).count()
        
        # Count logs
        log_create_count = db.query(Log).filter(
            Log.category == "User Activity",
            Log.action == "Customer Created"
        ).count()
        
        log_update_count = db.query(Log).filter(
            Log.category == "User Activity",
            Log.action == "Customer Updated"
        ).count()
        
        log_delete_count = db.query(Log).filter(
            Log.category == "User Activity",
            Log.action == "Customer Deleted"
        ).count()
        
        print(f"\n📦 Customers in Database:")
        print(f"   Total: {total_customers}")
        print(f"   Active: {active_customers}")
        print(f"   Inactive: {total_customers - active_customers}")
        
        print(f"\n🔍 Audit Trails:")
        print(f"   CREATE operations: {create_count}")
        print(f"   UPDATE operations: {update_count}")
        print(f"   DELETE operations: {delete_count}")
        print(f"   Total: {create_count + update_count + delete_count}")
        
        print(f"\n📋 Activity Logs:")
        print(f"   Customer Created: {log_create_count}")
        print(f"   Customer Updated: {log_update_count}")
        print(f"   Customer Deleted: {log_delete_count}")
        print(f"   Total: {log_create_count + log_update_count + log_delete_count}")
        
        # Check consistency
        print(f"\n✅ Consistency Check:")
        if create_count == log_create_count:
            print(f"   ✅ CREATE operations match: {create_count}")
        else:
            print(f"   ⚠️  CREATE mismatch: Audit={create_count}, Logs={log_create_count}")
        
        if update_count == log_update_count:
            print(f"   ✅ UPDATE operations match: {update_count}")
        else:
            print(f"   ⚠️  UPDATE mismatch: Audit={update_count}, Logs={log_update_count}")
        
        if delete_count == log_delete_count:
            print(f"   ✅ DELETE operations match: {delete_count}")
        else:
            print(f"   ⚠️  DELETE mismatch: Audit={delete_count}, Logs={log_delete_count}")
        
    finally:
        db.close()

if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("🔍 CRUD & AUDIT LOG CHECKER")
    print("=" * 80)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    try:
        # Check database
        customers = check_database()
        
        # Check audit trails
        audit_trails = check_audit_trails()
        
        # Check logs
        logs = check_logs()
        
        # Summary
        check_crud_summary()
        
        print("\n" + "=" * 80)
        print("✅ CHECK COMPLETE")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

