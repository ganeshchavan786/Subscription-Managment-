# 🔐 User Login & Permissions Guide

## ✅ Fixed Issues

### Problem: 401 Unauthorized Error on Login
**Root Cause:** User `admin@test.com` had role `staff` instead of `admin`

**Solution:** Created `scripts/fix_admin_user.py` to:
- Verify user exists
- Check password is correct
- Ensure user role is correct
- Ensure user is active
- Test authentication

## 📝 Default Test Users

After running `scripts/create_dummy_data.py` or `scripts/fix_admin_user.py`:

| Email | Password | Role | Access |
|-------|----------|------|--------|
| admin@test.com | Admin@123 | admin | Full system access |
| staff@test.com | Staff@123 | staff | Limited admin access |
| customer@test.com | Customer@123 | customer | Own data only |

## 🔧 Fixing User Login Issues

### Option 1: Use Fix Script (Recommended)
```bash
python scripts/fix_admin_user.py
```

This script will:
- ✅ Check if user exists
- ✅ Verify/fix password
- ✅ Ensure correct role
- ✅ Activate user if inactive
- ✅ Test authentication
- ✅ Initialize permissions if needed

### Option 2: Create New User via API
```bash
# Register new user
curl -X POST http://127.0.0.1:8008/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newadmin@test.com",
    "password": "Admin@123",
    "confirm_password": "Admin@123",
    "full_name": "New Admin",
    "role": "admin"
  }'
```

### Option 3: Use Dummy Data Script
```bash
python scripts/create_dummy_data.py
```

## 🔑 Permissions Setup

### Automatic Permissions
When you create a user with a role (admin, staff, customer), the system automatically:
1. Creates default permissions for that role
2. Links user to appropriate permissions based on role

### Manual Permission Check
To verify permissions are set up:
1. Login as admin
2. Go to Admin → Role and Permissions
3. Check that permissions exist for all roles

### Initialize Permissions
If permissions are missing:
```python
from app.database import SessionLocal
from app.services.permission_service import initialize_default_permissions

db = SessionLocal()
initialize_default_permissions(db)
db.close()
```

Or run:
```bash
python scripts/create_dummy_data.py
```

## 🚨 Common Login Issues

### 1. 401 Unauthorized Error
**Causes:**
- User doesn't exist
- Wrong password
- User is inactive (`is_active = False`)
- Password hash mismatch

**Fix:**
```bash
python scripts/fix_admin_user.py
```

### 2. User Exists But Can't Login
**Check:**
- User role is correct
- User is active
- Password is correct

**Fix:**
```bash
python scripts/fix_admin_user.py
```

### 3. No Permissions After Login
**Fix:**
1. Login as admin
2. Go to Admin → Role and Permissions
3. Run `initialize_default_permissions` if needed

## 📋 User Creation Checklist

When creating a new user, ensure:
- ✅ Email is unique
- ✅ Password meets strength requirements (min 8 chars, uppercase, lowercase, number, special char)
- ✅ Role is set correctly (admin, staff, customer)
- ✅ `is_active = True`
- ✅ Permissions are initialized for the role

## 🔍 Verify User Setup

### Check User in Database
```python
from app.database import SessionLocal
from app.models.user import User
from app.services.auth_service import authenticate_user

db = SessionLocal()
user = db.query(User).filter(User.email == "admin@test.com").first()
print(f"User: {user.email}")
print(f"Role: {user.role}")
print(f"Active: {user.is_active}")

# Test authentication
test_user = authenticate_user(db, "admin@test.com", "Admin@123")
if test_user:
    print("✅ Authentication works!")
else:
    print("❌ Authentication failed!")
```

## 🎯 Quick Fix Commands

```bash
# Fix admin user
python scripts/fix_admin_user.py

# Create all dummy users
python scripts/create_dummy_data.py

# Test authentication
python scripts/test_audit_trail.py
```

## 📝 Notes

1. **Password Storage:** Passwords are hashed with bcrypt, never stored in plain text
2. **Role-Based Access:** Permissions are automatically assigned based on role
3. **Active Status:** Only active users can login
4. **Last Login:** System tracks last login time automatically

## ✅ Success Indicators

After fixing, you should see:
- ✅ Login successful (no 401 error)
- ✅ User redirected to dashboard
- ✅ User dropdown shows in navbar
- ✅ Permissions work correctly
- ✅ Can access admin features (if admin role)

---

**Need Help?** Run `python scripts/fix_admin_user.py` to automatically fix most login issues!

