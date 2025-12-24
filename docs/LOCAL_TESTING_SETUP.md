# 🧪 Local Testing Setup Guide

**Port:** 8101 (Local Development)  
**Server Command:** `uvicorn app.main:app --reload --port 8101`

---

## 🚀 Quick Start

### Step 1: Start Server
```bash
uvicorn app.main:app --reload --port 8101
```

### Step 2: Run Test Script
```bash
python scripts/comprehensive_test_debug.py
```

Or use batch file:
```bash
.\tools\test_comprehensive.bat
```

---

## ⚙️ Configuration

### Test Script Configuration:
- **Base URL:** `http://localhost:8101`
- **Port:** 8101 (Local development)
- **Test Credentials:** admin@example.com / admin123

### Update Test Credentials:
Edit `scripts/comprehensive_test_debug.py`:
```python
BASE_URL = "http://localhost:8101"
TEST_USER_EMAIL = "your_email@example.com"
TEST_USER_PASSWORD = "your_password"
```

---

## 🔍 Browser Console Check

### Step 1: Open Page
```
http://localhost:8101/subscriptions
http://localhost:8101/customers
http://localhost:8101/products
http://localhost:8101/users
http://localhost:8101/reports
```

### Step 2: Open Console (F12)
Press **F12** → Go to **Console** tab

### Step 3: Run Error Check
```javascript
checkConsoleErrors()
```

### Step 4: Export Report (Optional)
```javascript
exportErrorReport()
```

---

## 📊 Test Coverage

### Backend Tests:
- ✅ Server connection check
- ✅ Authentication
- ✅ Subscriptions API
- ✅ Customers API
- ✅ Products API
- ✅ Users API
- ✅ Reports API

### Frontend Tests:
- ✅ All 8 pages load
- ✅ DataTable integration
- ✅ Template validation

### File Checks:
- ✅ DataTable files exist
- ✅ Template integration

---

## 🐛 Troubleshooting

### Issue: Server Not Running
**Error:** `Server is not running or not accessible`

**Fix:**
```bash
uvicorn app.main:app --reload --port 8101
```

### Issue: Authentication Failed
**Error:** `Login failed: 422`

**Fix:**
1. Check if admin user exists
2. Update credentials in test script
3. Or create test user with known credentials

### Issue: Port Already in Use
**Error:** `Address already in use`

**Fix:**
1. Check if another instance is running
2. Kill process on port 8101
3. Or use different port (update BASE_URL in script)

---

## 📝 Notes

- **Local Testing Only** - This setup is for local development
- **Port 8101** - Default local development port
- **No Docker** - Tests run against local server
- **Hot Reload** - Server auto-reloads on code changes

---

## ✅ Quick Commands

```bash
# Start server
uvicorn app.main:app --reload --port 8101

# Run tests
python scripts/comprehensive_test_debug.py

# Check browser console
# Open http://localhost:8101/subscriptions
# Press F12 → Console → checkConsoleErrors()
```

---

**Status:** Ready for Local Testing  
**Port:** 8101  
**Last Updated:** 2025-12-24

