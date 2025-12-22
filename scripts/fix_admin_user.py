"""
Script to verify and fix admin user for login
Creates admin@test.com user if it doesn't exist or fixes password/permissions
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.database import SessionLocal, init_db
from app.models.user import User
from app.services.auth_service import create_user, get_user_by_email, authenticate_user
from app.services.password_service import hash_password, verify_password
from app.services.permission_service import initialize_default_permissions

def check_and_fix_admin_user(db: Session):
    """Check and fix admin user"""
    print("=" * 60)
    print("Checking Admin User: admin@test.com")
    print("=" * 60)
    
    email = "admin@test.com"
    password = "Admin@123"
    
    # Check if user exists
    user = get_user_by_email(db, email)
    
    if not user:
        print(f"[INFO] User {email} does not exist. Creating...")
        try:
            user = create_user(
                db=db,
                email=email,
                password=password,
                full_name="Admin User",
                role="admin"
            )
            print(f"[OK] Created user: {email}")
            print(f"   - Role: {user.role}")
            print(f"   - Active: {user.is_active}")
            print(f"   - ID: {user.id}")
        except Exception as e:
            print(f"[ERROR] Failed to create user: {str(e)}")
            return False
    else:
        print(f"[INFO] User {email} exists")
        print(f"   - ID: {user.id}")
        print(f"   - Role: {user.role}")
        print(f"   - Active: {user.is_active}")
        
        # Check if password is correct
        if verify_password(password, user.password_hash):
            print(f"[OK] Password is correct")
        else:
            print(f"[WARNING] Password is incorrect. Updating...")
            try:
                user.password_hash = hash_password(password)
                db.commit()
                print(f"[OK] Password updated")
            except Exception as e:
                print(f"[ERROR] Failed to update password: {str(e)}")
                db.rollback()
                return False
        
        # Ensure user is active
        if not user.is_active:
            print(f"[WARNING] User is not active. Activating...")
            try:
                user.is_active = True
                db.commit()
                print(f"[OK] User activated")
            except Exception as e:
                print(f"[ERROR] Failed to activate user: {str(e)}")
                db.rollback()
                return False
        
        # Ensure role is admin
        if user.role != "admin":
            print(f"[WARNING] User role is '{user.role}'. Changing to 'admin'...")
            try:
                user.role = "admin"
                db.commit()
                print(f"[OK] Role updated to 'admin'")
            except Exception as e:
                print(f"[ERROR] Failed to update role: {str(e)}")
                db.rollback()
                return False
    
    # Test authentication
    print()
    print("=" * 60)
    print("Testing Authentication...")
    print("=" * 60)
    
    test_user = authenticate_user(db, email, password)
    if test_user:
        print(f"[OK] Authentication successful!")
        print(f"   - Email: {test_user.email}")
        print(f"   - Role: {test_user.role}")
        print(f"   - Active: {test_user.is_active}")
    else:
        print(f"[ERROR] Authentication failed!")
        return False
    
    return True

def ensure_permissions(db: Session):
    """Ensure default permissions are initialized"""
    print()
    print("=" * 60)
    print("Checking Permissions...")
    print("=" * 60)
    
    from app.models.permission import Permission
    permission_count = db.query(Permission).count()
    
    if permission_count == 0:
        print("[INFO] No permissions found. Initializing...")
        try:
            initialize_default_permissions(db)
            print("[OK] Default permissions initialized")
        except Exception as e:
            print(f"[ERROR] Failed to initialize permissions: {str(e)}")
            return False
    else:
        print(f"[OK] Permissions exist ({permission_count} permissions)")
    
    return True

def print_login_info():
    """Print login information"""
    print()
    print("=" * 60)
    print("Login Information")
    print("=" * 60)
    print()
    print("You can now login with:")
    print("  Email: admin@test.com")
    print("  Password: Admin@123")
    print()
    print("URL: http://127.0.0.1:8008/login")
    print()
    print("=" * 60)

def main():
    """Main function"""
    print("\n" + "=" * 60)
    print("ADMIN USER FIX SCRIPT")
    print("=" * 60)
    print()
    
    # Initialize database
    init_db()
    db: Session = SessionLocal()
    
    try:
        # Check and fix admin user
        if not check_and_fix_admin_user(db):
            print("\n[ERROR] Failed to fix admin user")
            return
        
        # Ensure permissions
        if not ensure_permissions(db):
            print("\n[WARNING] Permissions check failed, but user should still be able to login")
        
        # Print login info
        print_login_info()
        
        print("\n[SUCCESS] Admin user is ready for login!")
        
    except Exception as e:
        print(f"\n[ERROR] Failed: {str(e)}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()

