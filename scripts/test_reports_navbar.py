"""Test script to verify reports are loading for navbar"""
from app.database import SessionLocal
from app.models.user import User
from app.main import get_user_reports

db = SessionLocal()
try:
    user = db.query(User).filter(User.email == 'ganeshachavan@gmail.com').first()
    if user:
        print(f'User: {user.email}, Role: {user.role}')
        reports = get_user_reports(user)
        print(f'Reports found: {len(reports)}')
        for r in reports:
            print(f'  - {r["icon"]} {r["display_name"]} ({r["url"]})')
    else:
        print('User not found')
finally:
    db.close()

