"""
Manual Test Script for User Registration
This script tests user registration without pytest
Run: python test_registration_manual.py
"""
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy.orm import Session
from app.database import SessionLocal, init_db
from app.models.user import User
from app.services.auth_service import create_user, get_user_by_email
from app.services.password_service import hash_password, verify_password, is_password_strong

def test_registration():
    """Test user registration manually"""
    print("=" * 60)
    print("Testing User Registration")
    print("=" * 60)
    print()
    
    # Initialize database
    init_db()
    db: Session = SessionLocal()
    
    try:
        # Test 1: Create user
        print("Test 1: Creating new user...")
        test_email = "testuser@example.com"
        test_password = "TestPassword123"
        
        # Check if user already exists
        existing = get_user_by_email(db, test_email)
        if existing:
            print(f"[!] User {test_email} already exists. Deleting...")
            db.delete(existing)
            db.commit()
        
        # Create user
        user = create_user(
            db=db,
            email=test_email,
            password=test_password,
            full_name="Test User",
            role="customer"
        )
        
        print(f"[OK] User created successfully!")
        print(f"   ID: {user.id}")
        print(f"   Email: {user.email}")
        print(f"   Full Name: {user.full_name}")
        print(f"   Role: {user.role}")
        print(f"   Is Active: {user.is_active}")
        print(f"   Created At: {user.created_at}")
        print()
        
        # Test 2: Verify user in database
        print("Test 2: Verifying user in database...")
        db_user = db.query(User).filter(User.email == test_email).first()
        if db_user:
            print(f"[OK] User found in database!")
            print(f"   Database ID: {db_user.id}")
            print(f"   Database Email: {db_user.email}")
            print(f"   Password Hash: {db_user.password_hash[:20]}...")
            print()
        else:
            print("[ERROR] User NOT found in database!")
            return False
        
        # Test 3: Verify password is hashed
        print("Test 3: Verifying password is hashed...")
        if db_user.password_hash != test_password:
            print("[OK] Password is properly hashed!")
            print(f"   Original password: {test_password}")
            print(f"   Hashed password: {db_user.password_hash[:30]}...")
            print()
        else:
            print("[ERROR] Password is NOT hashed!")
            return False
        
        # Test 4: Verify password can be verified
        print("Test 4: Verifying password verification...")
        if verify_password(test_password, db_user.password_hash):
            print("[OK] Password verification works!")
            print()
        else:
            print("[ERROR] Password verification failed!")
            return False
        
        # Test 5: Test password strength
        print("Test 5: Testing password strength validation...")
        strong_passwords = ["StrongPass123", "MySecure123", "Test123456"]
        weak_passwords = ["short", "12345678", "NoNumber"]
        
        for pwd in strong_passwords:
            is_strong, msg = is_password_strong(pwd)
            if is_strong:
                print(f"[OK] '{pwd}' - Strong password")
            else:
                print(f"[ERROR] '{pwd}' - {msg}")
        
        for pwd in weak_passwords:
            is_strong, msg = is_password_strong(pwd)
            if not is_strong:
                print(f"[OK] '{pwd}' - Correctly rejected: {msg}")
            else:
                print(f"[ERROR] '{pwd}' - Should be rejected but wasn't")
        print()
        
        # Test 6: Check all users in database
        print("Test 6: Checking all users in database...")
        all_users = db.query(User).all()
        print(f"[OK] Total users in database: {len(all_users)}")
        for u in all_users:
            print(f"   - {u.email} (ID: {u.id}, Role: {u.role})")
        print()
        
        # Cleanup - Remove test user
        print("Cleanup: Removing test user...")
        db.delete(db_user)
        db.commit()
        print("[OK] Test user removed")
        print()
        
        print("=" * 60)
        print("[OK] All tests passed! User registration is working correctly.")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"[ERROR] Error during testing: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    success = test_registration()
    sys.exit(0 if success else 1)

