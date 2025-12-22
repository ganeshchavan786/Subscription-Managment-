"""
Reset admin user password to ensure it matches
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.database import SessionLocal, init_db
from app.models.user import User
from app.services.auth_service import get_user_by_email, authenticate_user
from app.services.password_service import hash_password, verify_password

def reset_admin_password(db: Session):
    """Reset admin password"""
    print("=" * 60)
    print("Resetting Admin Password")
    print("=" * 60)
    
    email = "admin@test.com"
    password = "Admin@123"
    
    user = get_user_by_email(db, email)
    if not user:
        print(f"[ERROR] User {email} not found!")
        return False
    
    print(f"[INFO] Found user: {email}")
    print(f"   - Current role: {user.role}")
    print(f"   - Active: {user.is_active}")
    print()
    
    # Hash new password
    print("[INFO] Hashing new password...")
    new_hash = hash_password(password)
    print(f"[OK] Password hashed")
    
    # Update password
    print("[INFO] Updating password in database...")
    user.password_hash = new_hash
    user.role = "admin"
    user.is_active = True
    db.commit()
    db.refresh(user)
    print(f"[OK] Password updated")
    print()
    
    # Verify password works
    print("=" * 60)
    print("Testing Password Verification...")
    print("=" * 60)
    
    # Test 1: Direct password verification
    print("\n[TEST 1] Direct password verification:")
    verify_result = verify_password(password, user.password_hash)
    print(f"   Result: {'PASS' if verify_result else 'FAIL'}")
    
    # Test 2: Authentication service
    print("\n[TEST 2] Authentication service:")
    auth_result = authenticate_user(db, email, password)
    if auth_result:
        print(f"   Result: PASS")
        print(f"   User: {auth_result.email}")
        print(f"   Role: {auth_result.role}")
    else:
        print(f"   Result: FAIL")
        return False
    
    # Test 3: Try different password variations
    print("\n[TEST 3] Testing password variations:")
    test_passwords = [
        ("Admin@123", "Correct password"),
        ("admin@123", "Lowercase A"),
        ("Admin@123 ", "With trailing space"),
        (" Admin@123", "With leading space"),
        ("Admin@123\n", "With newline"),
    ]
    
    for test_pwd, description in test_passwords:
        result = verify_password(test_pwd, user.password_hash)
        status = "PASS" if result else "FAIL"
        print(f"   [{status}] {description}: {test_pwd!r} (len={len(test_pwd)})")
    
    print()
    print("=" * 60)
    print("Login Information")
    print("=" * 60)
    print()
    print("Email: admin@test.com")
    print("Password: Admin@123")
    print("Password Length: 9 characters")
    print()
    print("IMPORTANT: Make sure you type the password EXACTLY as shown above")
    print("   - No spaces before or after")
    print("   - A is uppercase")
    print("   - @ and 123 are exactly as shown")
    print()
    
    return True

def main():
    """Main function"""
    print("\n" + "=" * 60)
    print("ADMIN PASSWORD RESET")
    print("=" * 60)
    print()
    
    init_db()
    db: Session = SessionLocal()
    
    try:
        if reset_admin_password(db):
            print("[SUCCESS] Password reset completed!")
        else:
            print("[ERROR] Password reset failed!")
    except Exception as e:
        print(f"\n[ERROR] Failed: {str(e)}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()

