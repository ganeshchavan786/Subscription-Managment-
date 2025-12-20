"""
Simple script to check users in database
Run: python check_users_in_db.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy.orm import Session
from app.database import SessionLocal, init_db
from app.models.user import User

def check_users():
    """Check all users in database"""
    print("=" * 60)
    print("Checking Users in Database")
    print("=" * 60)
    print()
    
    # Initialize database
    init_db()
    db: Session = SessionLocal()
    
    try:
        # Get all users
        users = db.query(User).all()
        
        print(f"Total users in database: {len(users)}")
        print()
        
        if len(users) == 0:
            print("No users found in database.")
            print("Try registering a user through the web interface.")
        else:
            print("Users found:")
            print("-" * 60)
            for user in users:
                print(f"ID: {user.id}")
                print(f"Email: {user.email}")
                print(f"Full Name: {user.full_name or 'N/A'}")
                print(f"Role: {user.role}")
                print(f"Customer ID: {user.customer_id or 'N/A'}")
                print(f"Is Active: {user.is_active}")
                print(f"Password Hash: {user.password_hash[:30]}...")
                print(f"Created At: {user.created_at}")
                print(f"Last Login: {user.last_login or 'Never'}")
                print("-" * 60)
                print()
        
        print("=" * 60)
        print("[OK] Database check complete!")
        print("=" * 60)
        
    except Exception as e:
        print(f"[ERROR] Error checking database: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    check_users()

