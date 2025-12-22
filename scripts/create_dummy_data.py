"""
Script to create dummy/test data for testing CRUD operations
Creates:
- Users (Admin, Staff, Customer)
- Permissions (default permissions)
- Email Settings (dummy configuration)
- Profile data
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.database import SessionLocal, init_db
from app.models.user import User
from app.models.email_settings import EmailSettings
from app.services.auth_service import create_user, get_user_by_email
from app.services.permission_service import initialize_default_permissions
from app.services.encryption_service import encrypt_password

def create_dummy_users(db: Session):
    """Create dummy users for testing"""
    print("=" * 60)
    print("Creating Dummy Users...")
    print("=" * 60)
    
    users_data = [
        {
            "email": "admin@test.com",
            "password": "Admin@123",
            "full_name": "Admin User",
            "role": "admin"
        },
        {
            "email": "staff@test.com",
            "password": "Staff@123",
            "full_name": "Staff User",
            "role": "staff"
        },
        {
            "email": "customer@test.com",
            "password": "Customer@123",
            "full_name": "Customer User",
            "role": "customer"
        }
    ]
    
    created_users = []
    for user_data in users_data:
        existing = get_user_by_email(db, user_data["email"])
        if existing:
            print(f"[SKIP] User {user_data['email']} already exists")
            created_users.append(existing)
        else:
            try:
                user = create_user(
                    db=db,
                    email=user_data["email"],
                    password=user_data["password"],
                    full_name=user_data["full_name"],
                    role=user_data["role"]
                )
                print(f"[OK] Created user: {user_data['email']} (Role: {user_data['role']})")
                created_users.append(user)
            except Exception as e:
                print(f"[ERROR] Failed to create user {user_data['email']}: {str(e)}")
    
    print()
    return created_users

def create_dummy_email_settings(db: Session):
    """Create dummy email settings for testing"""
    print("=" * 60)
    print("Creating Dummy Email Settings...")
    print("=" * 60)
    
    # Check if email settings already exist
    existing = db.query(EmailSettings).first()
    if existing:
        print("[SKIP] Email settings already exist")
        print(f"   Provider: {existing.provider}")
        print(f"   SMTP Host: {existing.smtp_host}")
        return existing
    
    try:
        # Encrypt dummy password using encryption service
        encrypted_password = encrypt_password("dummy_password")
        
        email_settings = EmailSettings(
            provider="gmail",
            smtp_host="smtp.gmail.com",
            smtp_port=587,
            smtp_username="test@example.com",
            smtp_password=encrypted_password,
            smtp_from_email="test@example.com",
            smtp_from_name="Test Application",
            smtp_use_tls=True,
            is_active=True
        )
        
        db.add(email_settings)
        db.commit()
        db.refresh(email_settings)
        
        print("[OK] Created email settings:")
        print(f"   Provider: {email_settings.provider}")
        print(f"   SMTP Host: {email_settings.smtp_host}")
        print(f"   SMTP Port: {email_settings.smtp_port}")
        print(f"   From Email: {email_settings.smtp_from_email}")
        print(f"   Use TLS: {email_settings.smtp_use_tls}")
        print(f"   Is Active: {email_settings.is_active}")
        print()
        print("[NOTE] These are dummy settings. Update with real credentials for actual email sending.")
        
        return email_settings
    except Exception as e:
        print(f"[ERROR] Failed to create email settings: {str(e)}")
        db.rollback()
        return None

def initialize_permissions(db: Session):
    """Initialize default permissions"""
    print("=" * 60)
    print("Initializing Default Permissions...")
    print("=" * 60)
    
    try:
        initialize_default_permissions(db)
        print("[OK] Default permissions initialized successfully")
        print()
        return True
    except Exception as e:
        print(f"[ERROR] Failed to initialize permissions: {str(e)}")
        return False

def print_summary(db: Session):
    """Print summary of created data"""
    print("=" * 60)
    print("Summary")
    print("=" * 60)
    
    # Count users
    user_count = db.query(User).count()
    print(f"Total Users: {user_count}")
    
    # Count email settings
    email_count = db.query(EmailSettings).count()
    print(f"Email Settings: {email_count}")
    
    # Count permissions
    from app.models.permission import Permission
    permission_count = db.query(Permission).count()
    print(f"Total Permissions: {permission_count}")
    
    print()
    print("Test Users Created:")
    print("  - admin@test.com / Admin@123 (Admin)")
    print("  - staff@test.com / Staff@123 (Staff)")
    print("  - customer@test.com / Customer@123 (Customer)")
    print()
    print("=" * 60)

def main():
    """Main function to create all dummy data"""
    print("\n" + "=" * 60)
    print("DUMMY DATA CREATION SCRIPT")
    print("=" * 60)
    print()
    print("This script will create:")
    print("  1. Dummy Users (Admin, Staff, Customer)")
    print("  2. Default Permissions")
    print("  3. Dummy Email Settings")
    print()
    
    # Initialize database
    init_db()
    db: Session = SessionLocal()
    
    try:
        # Create dummy users
        users = create_dummy_users(db)
        
        # Initialize permissions
        initialize_permissions(db)
        
        # Create dummy email settings
        email_settings = create_dummy_email_settings(db)
        
        # Print summary
        print_summary(db)
        
        print("[SUCCESS] Dummy data creation completed!")
        print()
        print("You can now test:")
        print("  - User login with: admin@test.com / Admin@123")
        print("  - Permission management in Admin page")
        print("  - Email settings in Admin page")
        print("  - Profile updates")
        
    except Exception as e:
        print(f"\n[ERROR] Failed to create dummy data: {str(e)}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()

