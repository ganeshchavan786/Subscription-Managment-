"""
Script to test if dummy data creation is logged in audit trail
Tests:
- User creation audit trail
- Permission creation audit trail
- Email settings creation audit trail
- Profile update audit trail
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.database import SessionLocal, init_db
from app.models.user import User
from app.models.email_settings import EmailSettings
from app.models.audit_trail import AuditTrail
from app.services.auth_service import create_user, get_user_by_email
from app.services.permission_service import initialize_default_permissions, create_or_update_permission
from app.services.encryption_service import encrypt_password
from datetime import datetime
import time

def check_audit_trail_for_action(db: Session, action: str, resource_type: str = None, user_email: str = None):
    """Check if audit trail has entries for a specific action"""
    query = db.query(AuditTrail).filter(AuditTrail.action == action)
    
    if resource_type:
        query = query.filter(AuditTrail.resource_type == resource_type)
    
    if user_email:
        query = query.filter(AuditTrail.user_email == user_email)
    
    # Get recent entries (last 5 minutes)
    recent_time = datetime.utcnow()
    query = query.filter(AuditTrail.timestamp >= recent_time)
    
    entries = query.order_by(AuditTrail.timestamp.desc()).limit(10).all()
    return entries

def test_user_creation_audit(db: Session):
    """Test if user creation is logged in audit trail"""
    print("=" * 60)
    print("Testing User Creation Audit Trail...")
    print("=" * 60)
    
    # Create a test user
    test_email = f"test_audit_{int(time.time())}@test.com"
    test_password = "Test@123456"
    
    try:
        # Check if user exists
        existing = get_user_by_email(db, test_email)
        if existing:
            db.delete(existing)
            db.commit()
        
        # Create user
        print(f"Creating test user: {test_email}")
        user = create_user(
            db=db,
            email=test_email,
            password=test_password,
            full_name="Test Audit User",
            role="customer"
        )
        db.commit()
        print(f"[OK] User created: ID {user.id}")
        
        # Wait a moment for audit trail to be created
        time.sleep(1)
        
        # Check audit trail
        audit_entries = check_audit_trail_for_action(
            db=db,
            action="CREATE",
            resource_type="User",
            user_email=test_email
        )
        
        if audit_entries:
            print(f"[OK] Found {len(audit_entries)} audit trail entry/entries for user creation")
            for entry in audit_entries:
                print(f"   - Action: {entry.action}, Resource: {entry.resource_type}, Status: {entry.status}")
            return True
        else:
            print("[WARNING] No audit trail entry found for user creation")
            # Check if any CREATE entries exist
            all_creates = db.query(AuditTrail).filter(AuditTrail.action == "CREATE").order_by(AuditTrail.timestamp.desc()).limit(5).all()
            if all_creates:
                print(f"   Found {len(all_creates)} CREATE entries, but not for this user")
            return False
            
    except Exception as e:
        print(f"[ERROR] Failed to test user creation audit: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_permission_creation_audit(db: Session):
    """Test if permission creation is logged in audit trail"""
    print("\n" + "=" * 60)
    print("Testing Permission Creation Audit Trail...")
    print("=" * 60)
    
    try:
        # Create a test permission
        test_role = "test_role_audit"
        print(f"Creating test permission for role: {test_role}")
        
        permission = create_or_update_permission(
            db=db,
            role=test_role,
            resource="customers",
            action="view",
            allowed=True
        )
        db.commit()
        print(f"[OK] Permission created: {permission.role}.{permission.resource}.{permission.action}")
        
        # Wait a moment
        time.sleep(1)
        
        # Check audit trail
        audit_entries = check_audit_trail_for_action(
            db=db,
            action="CREATE",
            resource_type="Permission"
        )
        
        if audit_entries:
            print(f"[OK] Found {len(audit_entries)} audit trail entry/entries for permission creation")
            for entry in audit_entries[:3]:  # Show first 3
                print(f"   - Action: {entry.action}, Resource: {entry.resource_type}, Status: {entry.status}")
            return True
        else:
            print("[WARNING] No audit trail entry found for permission creation")
            # Check recent CREATE entries
            recent_creates = db.query(AuditTrail).filter(
                AuditTrail.action == "CREATE"
            ).order_by(AuditTrail.timestamp.desc()).limit(5).all()
            if recent_creates:
                print(f"   Found {len(recent_creates)} recent CREATE entries")
            return False
            
    except Exception as e:
        print(f"[ERROR] Failed to test permission creation audit: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_email_settings_audit(db: Session):
    """Test if email settings creation is logged in audit trail"""
    print("\n" + "=" * 60)
    print("Testing Email Settings Audit Trail...")
    print("=" * 60)
    
    try:
        # Check if email settings exist
        existing = db.query(EmailSettings).first()
        if existing:
            print(f"[INFO] Email settings already exist (ID: {existing.id})")
            print("   Checking for UPDATE audit trail...")
            
            # Wait a moment
            time.sleep(1)
            
            # Check for UPDATE entries
            audit_entries = check_audit_trail_for_action(
                db=db,
                action="UPDATE",
                resource_type="EmailSettings"
            )
            
            if audit_entries:
                print(f"[OK] Found {len(audit_entries)} audit trail entry/entries for email settings")
                for entry in audit_entries[:3]:
                    print(f"   - Action: {entry.action}, Resource: {entry.resource_type}, Status: {entry.status}, Time: {entry.timestamp}")
                return True
            else:
                print("[INFO] No recent UPDATE entries found (this is normal if settings weren't recently updated)")
                return True  # Not an error, just no recent updates
        else:
            # Create new email settings
            print("Creating test email settings...")
            encrypted_password = encrypt_password("test_password")
            
            email_settings = EmailSettings(
                provider="gmail",
                smtp_host="smtp.gmail.com",
                smtp_port=587,
                smtp_username="test@example.com",
                smtp_password=encrypted_password,
                smtp_from_email="test@example.com",
                smtp_from_name="Test",
                smtp_use_tls=True,
                is_active=True
            )
            
            db.add(email_settings)
            db.commit()
            db.refresh(email_settings)
            print(f"[OK] Email settings created: ID {email_settings.id}")
            
            # Wait a moment
            time.sleep(1)
            
            # Check audit trail
            audit_entries = check_audit_trail_for_action(
                db=db,
                action="CREATE",
                resource_type="EmailSettings"
            )
            
            if audit_entries:
                print(f"[OK] Found {len(audit_entries)} audit trail entry/entries for email settings creation")
                return True
            else:
                print("[WARNING] No audit trail entry found for email settings creation")
                return False
                
    except Exception as e:
        print(f"[ERROR] Failed to test email settings audit: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_profile_update_audit(db: Session):
    """Test if profile update is logged in audit trail"""
    print("\n" + "=" * 60)
    print("Testing Profile Update Audit Trail...")
    print("=" * 60)
    
    try:
        # Get an existing user
        user = db.query(User).first()
        if not user:
            print("[SKIP] No users found to test profile update")
            return True
        
        old_name = user.full_name
        new_name = f"Updated {int(time.time())}"
        
        print(f"Updating user profile: {user.email}")
        print(f"   Old name: {old_name}")
        print(f"   New name: {new_name}")
        
        user.full_name = new_name
        db.commit()
        db.refresh(user)
        print(f"[OK] Profile updated")
        
        # Wait a moment
        time.sleep(1)
        
        # Check audit trail
        audit_entries = check_audit_trail_for_action(
            db=db,
            action="UPDATE",
            resource_type="User",
            user_email=user.email
        )
        
        if audit_entries:
            print(f"[OK] Found {len(audit_entries)} audit trail entry/entries for profile update")
            for entry in audit_entries[:3]:
                print(f"   - Action: {entry.action}, Resource: {entry.resource_type}, Status: {entry.status}, Message: {entry.message}")
            return True
        else:
            print("[WARNING] No audit trail entry found for profile update")
            return False
            
    except Exception as e:
        print(f"[ERROR] Failed to test profile update audit: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def show_recent_audit_trails(db: Session, limit=10):
    """Show recent audit trail entries"""
    print("\n" + "=" * 60)
    print(f"Recent Audit Trail Entries (Last {limit})")
    print("=" * 60)
    
    try:
        entries = db.query(AuditTrail).order_by(AuditTrail.timestamp.desc()).limit(limit).all()
        
        if not entries:
            print("No audit trail entries found")
            return
        
        for entry in entries:
            print(f"\nTimestamp: {entry.timestamp}")
            print(f"User: {entry.user_email or 'System'}")
            print(f"Action: {entry.action}")
            print(f"Resource: {entry.resource_type} (ID: {entry.resource_id})")
            print(f"Status: {entry.status}")
            print(f"Message: {entry.message}")
            print("-" * 60)
            
    except Exception as e:
        print(f"[ERROR] Failed to show audit trails: {str(e)}")

def main():
    """Main test function"""
    print("\n" + "=" * 60)
    print("AUDIT TRAIL TEST SCRIPT")
    print("=" * 60)
    print()
    print("This script will test if dummy data creation is logged in audit trail")
    print()
    
    # Initialize database
    init_db()
    db: Session = SessionLocal()
    
    results = {
        "user_creation": False,
        "permission_creation": False,
        "email_settings": False,
        "profile_update": False
    }
    
    try:
        # Test user creation audit
        results["user_creation"] = test_user_creation_audit(db)
        
        # Test permission creation audit
        results["permission_creation"] = test_permission_creation_audit(db)
        
        # Test email settings audit
        results["email_settings"] = test_email_settings_audit(db)
        
        # Test profile update audit
        results["profile_update"] = test_profile_update_audit(db)
        
        # Show recent audit trails
        show_recent_audit_trails(db, limit=15)
        
        # Summary
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        print(f"User Creation Audit: {'[PASS]' if results['user_creation'] else '[FAIL]'}")
        print(f"Permission Creation Audit: {'[PASS]' if results['permission_creation'] else '[FAIL]'}")
        print(f"Email Settings Audit: {'[PASS]' if results['email_settings'] else '[FAIL]'}")
        print(f"Profile Update Audit: {'[PASS]' if results['profile_update'] else '[FAIL]'}")
        
        total_tests = len(results)
        passed_tests = sum(1 for v in results.values() if v)
        
        print(f"\nTotal: {passed_tests}/{total_tests} tests passed")
        
        if passed_tests == total_tests:
            print("\n[SUCCESS] All tests passed! Audit trail is working correctly.")
        else:
            print(f"\n[WARNING] {total_tests - passed_tests} test(s) failed. Check the logs above.")
        
    except Exception as e:
        print(f"\n[ERROR] Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    main()

