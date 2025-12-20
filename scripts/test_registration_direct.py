"""
Direct database test for registration
This bypasses the API and tests directly
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy.orm import Session
from app.database import SessionLocal, init_db
from app.models.user import User
from app.services.auth_service import create_user, get_user_by_email
from app.services.password_service import hash_password, verify_password

def test_direct_registration():
    """Test registration directly in database"""
    print("=" * 60)
    print("Direct Database Registration Test")
    print("=" * 60)
    print()
    
    init_db()
    db: Session = SessionLocal()
    
    try:
        # Test data
        email = "ganeshachavan@gmail.com"
        password = "Swami@996633"
        full_name = "Ganesh Chavan"
        
        print(f"Email: {email}")
        print(f"Full Name: {full_name}")
        print()
        
        # Check if user exists
        existing = get_user_by_email(db, email)
        if existing:
            print(f"[!] User {email} already exists!")
            print(f"    ID: {existing.id}")
            print(f"    Created: {existing.created_at}")
            print()
            print("User details:")
            print(f"  ID: {existing.id}")
            print(f"  Email: {existing.email}")
            print(f"  Full Name: {existing.full_name}")
            print(f"  Role: {existing.role}")
            print(f"  Is Active: {existing.is_active}")
            print(f"  Password Hash: {existing.password_hash[:30]}...")
            print(f"  Created At: {existing.created_at}")
            print()
            
            # Test password verification
            print("Testing password verification...")
            if verify_password(password, existing.password_hash):
                print("[OK] Password verification successful!")
            else:
                print("[ERROR] Password verification failed!")
            
            return True
        else:
            print("[!] User does not exist. Creating...")
            print()
            
            # Test password hashing first
            print("Step 1: Testing password hashing...")
            try:
                password_hash = hash_password(password)
                print(f"[OK] Password hashed successfully!")
                print(f"    Hash: {password_hash[:30]}...")
                print()
            except Exception as e:
                print(f"[ERROR] Password hashing failed: {str(e)}")
                return False
            
            # Create user
            print("Step 2: Creating user in database...")
            try:
                user = create_user(
                    db=db,
                    email=email,
                    password=password,
                    full_name=full_name,
                    role="customer"
                )
                print(f"[OK] User created successfully!")
                print(f"    ID: {user.id}")
                print(f"    Email: {user.email}")
                print(f"    Full Name: {user.full_name}")
                print(f"    Role: {user.role}")
                print()
                
                # Verify in database
                print("Step 3: Verifying user in database...")
                db_user = db.query(User).filter(User.email == email).first()
                if db_user:
                    print(f"[OK] User found in database!")
                    print(f"    Database ID: {db_user.id}")
                    print(f"    Database Email: {db_user.email}")
                    return True
                else:
                    print("[ERROR] User NOT found in database!")
                    return False
                    
            except Exception as e:
                print(f"[ERROR] User creation failed: {str(e)}")
                import traceback
                traceback.print_exc()
                return False
        
    except Exception as e:
        print(f"[ERROR] Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()
    
    print()
    print("=" * 60)

if __name__ == "__main__":
    success = test_direct_registration()
    sys.exit(0 if success else 1)

