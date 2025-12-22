"""
Comprehensive Users CRUD Test Script
Creates, Updates, and Deletes users
"""
import sys
import os
from pathlib import Path
import random
from datetime import datetime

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
from app.database import SessionLocal
from app.models.user import User
from app.models.customer import Customer
from app.models.audit_trail import AuditTrail
from app.models.log import Log
from app.services.audit_service import log_create, log_update, log_delete
from app.services.log_service import create_log
from app.services.auth_service import create_user
from app.services.password_service import hash_password
from sqlalchemy import desc

# Sample data
FIRST_NAMES = ["Raj", "Priya", "Amit", "Sneha", "Vikram", "Anjali", "Rahul", "Kavita", "Suresh", "Meera"]
LAST_NAMES = ["Patel", "Sharma", "Kumar", "Singh", "Desai", "Joshi", "Mehta", "Shah", "Reddy", "Nair"]
DOMAINS = ["gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "company.com"]
ROLES = ["admin", "customer", "staff"]

def get_random_email():
    first = random.choice(FIRST_NAMES)
    last = random.choice(LAST_NAMES)
    domain = random.choice(DOMAINS)
    return f"{first.lower()}.{last.lower()}{random.randint(1, 999)}@{domain}"

def serialize_model(model):
    """Convert SQLAlchemy model to JSON-serializable dict"""
    result = {}
    for key, value in model.__dict__.items():
        if not key.startswith('_'):
            if isinstance(value, datetime):
                result[key] = value.isoformat()
            elif hasattr(value, '__dict__'):
                # Skip SQLAlchemy internal objects
                continue
            else:
                result[key] = value
    return result

def test_users_crud(db: Session, admin_user: User):
    """Test User CRUD operations"""
    print("\n" + "=" * 80)
    print("👤 TESTING USER CRUD OPERATIONS")
    print("=" * 80)
    
    created_users = []
    
    # Get some customers for linking
    customers = db.query(Customer).limit(5).all()
    
    # CREATE 10 users
    print("\n📝 Creating 10 users...")
    for i in range(10):
        email = get_random_email()
        full_name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        role = random.choice(ROLES)
        customer_id = random.choice(customers).id if customers else None
        
        # Create user using the service
        user = create_user(
            db=db,
            email=email,
            password="TestPass123!@#",  # Strong password
            full_name=full_name,
            role=role,
            customer_id=customer_id
        )
        
        created_users.append(user)
        
        # Log creation
        create_log(
            db=db,
            level="INFO",
            category="Admin",
            action="User Created",
            message=f"Admin {admin_user.email} created new user: {email} (Role: {role})",
            user_id=admin_user.id,
            user_email=admin_user.email,
            ip_address="127.0.0.1",
            status="Success",
            details={"created_user_id": user.id, "created_user_email": user.email, "role": role}
        )
        
        log_create(
            db=db,
            user_id=admin_user.id,
            user_email=admin_user.email,
            resource_type="User",
            resource_id=user.id,
            new_values={
                "email": user.email,
                "full_name": user.full_name,
                "role": user.role,
                "customer_id": user.customer_id,
                "is_active": user.is_active
            },
            ip_address="127.0.0.1",
            user_agent="CRUD-Test-Script",
            message=f"User '{user.email}' created by admin"
        )
        
        print(f"   ✅ Created: {user.email} (ID: {user.id}, Role: {user.role})")
    
    print(f"\n✅ Created {len(created_users)} users")
    
    # UPDATE all 10 users
    print("\n📝 Updating all 10 users...")
    for user in created_users:
        old_values = {
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "customer_id": user.customer_id,
            "is_active": user.is_active
        }
        
        # Update some fields
        user.full_name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        # Change role randomly (admin can do this)
        user.role = random.choice(ROLES)
        # Update customer link
        if customers:
            user.customer_id = random.choice(customers).id
        
        db.commit()
        db.refresh(user)
        
        new_values = {
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "customer_id": user.customer_id,
            "is_active": user.is_active
        }
        
        # Log update
        if old_values["role"] != new_values["role"]:
            create_log(
                db=db,
                level="INFO",
                category="Admin",
                action="User Role Changed",
                message=f"Admin {admin_user.email} changed role of {user.email}: {old_values['role']} → {user.role}",
                user_id=admin_user.id,
                user_email=admin_user.email,
                ip_address="127.0.0.1",
                status="Success",
                details={"target_user_id": user.id, "old_role": old_values["role"], "new_role": user.role}
            )
        else:
            create_log(
                db=db,
                level="INFO",
                category="User Activity",
                action="User Updated",
                message=f"User updated: {user.email}",
                user_id=admin_user.id,
                user_email=admin_user.email,
                ip_address="127.0.0.1",
                status="Success",
                details={"target_user_id": user.id, "updated_fields": ["full_name", "customer_id"]}
            )
        
        log_update(
            db=db,
            user_id=admin_user.id,
            user_email=admin_user.email,
            resource_type="User",
            resource_id=user.id,
            old_values=old_values,
            new_values=new_values,
            ip_address="127.0.0.1",
            user_agent="CRUD-Test-Script",
            message=f"User '{user.email}' updated"
        )
        
        print(f"   ✅ Updated: {user.email} (ID: {user.id}, Role: {user.role})")
    
    print(f"\n✅ Updated {len(created_users)} users")
    
    # DELETE 5 users (but not the admin user)
    print("\n📝 Deleting 5 users...")
    users_to_delete = [u for u in created_users[:5] if u.id != admin_user.id]
    
    for user in users_to_delete:
        old_values = {
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "customer_id": user.customer_id,
            "is_active": user.is_active
        }
        
        user_id = user.id
        user_email = user.email
        user_role = user.role
        
        db.delete(user)
        db.commit()
        
        # Log deletion
        create_log(
            db=db,
            level="INFO",
            category="Admin",
            action="User Deleted",
            message=f"Admin {admin_user.email} deleted user: {user_email} (Role: {user_role})",
            user_id=admin_user.id,
            user_email=admin_user.email,
            ip_address="127.0.0.1",
            status="Success",
            details={"deleted_user_id": user_id, "deleted_user_email": user_email}
        )
        
        log_delete(
            db=db,
            user_id=admin_user.id,
            user_email=admin_user.email,
            resource_type="User",
            resource_id=user_id,
            old_values=old_values,
            ip_address="127.0.0.1",
            user_agent="CRUD-Test-Script",
            message=f"User '{user_email}' deleted"
        )
        
        print(f"   ✅ Deleted: {user_email} (ID: {user_id})")
        created_users.remove(user)
    
    print(f"\n✅ Deleted {len(users_to_delete)} users, {len(created_users)} remaining")
    
    return created_users

def verify_users_crud(db: Session):
    """Verify User CRUD operations in database and logs"""
    print("\n" + "=" * 80)
    print("✅ VERIFYING USER CRUD OPERATIONS")
    print("=" * 80)
    
    # Count users
    total_users = db.query(User).count()
    print(f"\n📊 Users in Database: {total_users}")
    
    # Count by role
    admin_count = db.query(User).filter(User.role == "admin").count()
    customer_count = db.query(User).filter(User.role == "customer").count()
    staff_count = db.query(User).filter(User.role == "staff").count()
    
    print(f"   Admin: {admin_count}")
    print(f"   Customer: {customer_count}")
    print(f"   Staff: {staff_count}")
    
    # Count audit trails
    user_audit = db.query(AuditTrail).filter(AuditTrail.resource_type == "User").count()
    
    print(f"\n🔍 Audit Trails:")
    print(f"   User operations: {user_audit}")
    
    # Count activity logs
    user_logs = db.query(Log).filter(
        Log.category.in_(["Admin", "User Activity"]),
        Log.action.in_(["User Created", "User Updated", "User Deleted", "User Role Changed"])
    ).count()
    
    print(f"\n📋 Activity Logs:")
    print(f"   User operations: {user_logs}")
    
    # Breakdown by action
    print(f"\n📝 Breakdown by Action:")
    
    user_create = db.query(AuditTrail).filter(
        AuditTrail.resource_type == "User",
        AuditTrail.action == "CREATE"
    ).count()
    user_update = db.query(AuditTrail).filter(
        AuditTrail.resource_type == "User",
        AuditTrail.action == "UPDATE"
    ).count()
    user_delete = db.query(AuditTrail).filter(
        AuditTrail.resource_type == "User",
        AuditTrail.action == "DELETE"
    ).count()
    
    print(f"\n   Users:")
    print(f"      CREATE: {user_create}")
    print(f"      UPDATE: {user_update}")
    print(f"      DELETE: {user_delete}")
    print(f"      Total: {user_create + user_update + user_delete}")
    
    # Count logs by action
    log_create_count = db.query(Log).filter(
        Log.action == "User Created"
    ).count()
    log_update_count = db.query(Log).filter(
        Log.action.in_(["User Updated", "User Role Changed"])
    ).count()
    log_delete_count = db.query(Log).filter(
        Log.action == "User Deleted"
    ).count()
    
    print(f"\n   Activity Logs:")
    print(f"      User Created: {log_create_count}")
    print(f"      User Updated/Role Changed: {log_update_count}")
    print(f"      User Deleted: {log_delete_count}")
    print(f"      Total: {log_create_count + log_update_count + log_delete_count}")
    
    # Consistency check
    print(f"\n✅ Consistency Check:")
    if user_create == log_create_count:
        print(f"   ✅ CREATE operations match: {user_create}")
    else:
        print(f"   ⚠️  CREATE mismatch: Audit={user_create}, Logs={log_create_count}")
    
    if user_update == log_update_count:
        print(f"   ✅ UPDATE operations match: {user_update}")
    else:
        print(f"   ⚠️  UPDATE mismatch: Audit={user_update}, Logs={log_update_count}")
    
    if user_delete == log_delete_count:
        print(f"   ✅ DELETE operations match: {user_delete}")
    else:
        print(f"   ⚠️  DELETE mismatch: Audit={user_delete}, Logs={log_delete_count}")

if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("🧪 USER CRUD TEST")
    print("=" * 80)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    db = SessionLocal()
    try:
        # Get first admin user
        admin_user = db.query(User).filter(User.role == "admin").first()
        if not admin_user:
            print("❌ No admin user found. Please create an admin user first.")
            sys.exit(1)
        
        print(f"👤 Using admin user: {admin_user.email} (ID: {admin_user.id})\n")
        
        # Test Users CRUD
        remaining_users = test_users_crud(db, admin_user)
        
        # Verify all operations
        verify_users_crud(db)
        
        print("\n" + "=" * 80)
        print("✅ ALL TESTS COMPLETED SUCCESSFULLY!")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

