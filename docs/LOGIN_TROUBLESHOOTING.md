# 🔍 Login Troubleshooting Guide

## ✅ Current Status

**User Verified:**
- ✅ Email: `admin@test.com`
- ✅ Password: `Admin@123`
- ✅ Role: `admin`
- ✅ Active: `True`
- ✅ Password Hash: Valid
- ✅ Password Verification: Working

## 🐛 Common Issues & Solutions

### 1. 401 Unauthorized Error

**Possible Causes:**
- Wrong password (check for typos, case sensitivity)
- Email has whitespace
- Password has whitespace
- Server not running
- API endpoint incorrect

**Solutions:**

#### Check Password
- Make sure password is exactly: `Admin@123`
- Check for extra spaces before/after
- Check case sensitivity (A is uppercase)

#### Check Email
- Make sure email is exactly: `admin@test.com`
- No spaces before/after

#### Check Server
```bash
# Make sure server is running
python -m uvicorn app.main:app --reload --port 8008
```

#### Test API Directly
```bash
# Using curl
curl -X POST http://127.0.0.1:8008/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@test.com", "password": "Admin@123"}'
```

Or use the test script:
```bash
python scripts/test_login_api.py
```

### 2. "Dropdown elements not found" Warning

**This is NOT an error!** It's just a console log message.

**Why it appears:**
- The login page doesn't have a user dropdown menu
- The JavaScript tries to initialize it but doesn't find it
- This is expected behavior on the login page

**Solution:** Ignore this warning. It doesn't affect login functionality.

### 3. Network/Connection Errors

**Check:**
1. Server is running on port 8008
2. Browser console for CORS errors
3. Network tab in browser DevTools

**Solution:**
- Restart the server
- Clear browser cache
- Check firewall settings

## 🔧 Debugging Steps

### Step 1: Check Browser Console
1. Open browser DevTools (F12)
2. Go to Console tab
3. Try to login
4. Check for error messages

### Step 2: Check Network Tab
1. Open browser DevTools (F12)
2. Go to Network tab
3. Try to login
4. Check the `/api/auth/login` request:
   - Status code
   - Request payload
   - Response

### Step 3: Verify User in Database
```bash
python scripts/fix_admin_user.py
```

### Step 4: Test API Directly
```bash
python scripts/test_login_api.py
```

## 📝 Login Credentials

**Default Test Users:**

| Email | Password | Role |
|-------|----------|------|
| admin@test.com | Admin@123 | admin |
| staff@test.com | Staff@123 | staff |
| customer@test.com | Customer@123 | customer |

## 🔑 Password Requirements

- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one number
- At least one special character

## 🛠️ Quick Fixes

### Fix User
```bash
python scripts/fix_admin_user.py
```

### Create All Users
```bash
python scripts/create_dummy_data.py
```

### Reset Password (via script)
Edit `scripts/fix_admin_user.py` and change the password, then run it.

## 📊 Expected Behavior

**Successful Login:**
1. Form submits
2. API returns 200 status
3. Token saved to localStorage
4. Sweet alert shows "Login Successful"
5. Redirects to `/dashboard`

**Failed Login:**
1. Form submits
2. API returns 401 status
3. Sweet alert shows "Login Failed"
4. User stays on login page

## 🚨 If Still Not Working

1. **Check Server Logs:**
   - Look at terminal where server is running
   - Check for error messages

2. **Check Database:**
   ```python
   from app.database import SessionLocal
   from app.models.user import User
   
   db = SessionLocal()
   user = db.query(User).filter(User.email == "admin@test.com").first()
   print(user.email, user.role, user.is_active)
   ```

3. **Test Authentication:**
   ```python
   from app.database import SessionLocal
   from app.services.auth_service import authenticate_user
   
   db = SessionLocal()
   user = authenticate_user(db, "admin@test.com", "Admin@123")
   print("Auth result:", user is not None)
   ```

4. **Clear Browser Data:**
   - Clear localStorage
   - Clear cookies
   - Hard refresh (Ctrl+Shift+R)

---

**Need More Help?** Check the server logs and browser console for specific error messages.

