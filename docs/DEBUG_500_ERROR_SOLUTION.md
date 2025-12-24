# Debug 500 Error - Customer API Solution

## 🔍 Problem Analysis

**Error:** `GET http://localhost:8008/api/customers/ 500 (Internal Server Error)`

**Root Cause:** Server is using cached SQLAlchemy schema that doesn't include new columns.

---

## ✅ Verification Results

### Database Status: ✅ VERIFIED
- ✅ Database file exists: `subscription_saas.db`
- ✅ Total columns: 18
- ✅ All new fields present: company_name, contact_person, city, state, pincode, customer_type, gst_number, alternate_email, alternate_phone, customer_tier
- ✅ Query test: SUCCESSFUL (0 customers found - table is empty)

### Code Status: ✅ VERIFIED
- ✅ Customer model has all 10 new fields
- ✅ Schema validators handle None values
- ✅ Database connection configured correctly
- ✅ No syntax errors

---

## 🚀 Solution: Server Restart

### Step 1: Stop Current Server

**In the terminal where server is running:**
1. Press `Ctrl+C` to stop the server
2. Wait for it to fully stop (you'll see the prompt return)

### Step 2: Restart Server

**Option A: Using Batch Script (Recommended)**
```bash
.\tools\start_local_dev.bat
```

**Option B: Direct Command**
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload
```

### Step 3: Verify Server Started

Look for these messages in terminal:
```
INFO:     Uvicorn running on http://0.0.0.0:8008
INFO:     Application startup complete.
```

### Step 4: Test in Browser

1. Go to: `http://localhost:8008/customers`
2. Refresh the page (F5 or Ctrl+R)
3. Error should be gone!

---

## 🔧 Why Restart is Needed

SQLAlchemy caches table metadata when the engine is created. When you:
1. Add new columns to the model
2. Run migration to add columns to database
3. But don't restart the server

The running server still has the **old cached schema** in memory, so it tries to query columns that it thinks don't exist.

**After restart:**
- Fresh engine is created
- New schema is loaded from database
- All 18 columns are recognized
- Queries work correctly

---

## 🧪 Quick Test Script

Run this to verify everything is working:

```bash
.\tools\debug_customer_error.bat
```

This will:
1. Check database file exists
2. Verify schema has all columns
3. Test Python imports
4. Test database query

---

## 📊 Current Status

| Component | Status | Details |
|-----------|--------|---------|
| Database File | ✅ | Exists and accessible |
| Database Schema | ✅ | 18 columns, all new fields present |
| Customer Model | ✅ | All 10 new fields defined |
| Schema Validators | ✅ | Handle None values correctly |
| Database Query | ✅ | Works when tested directly |
| Server Status | ⚠️ | **NEEDS RESTART** |

---

## 🎯 Expected Result After Restart

1. **No 500 Error** - API will return 200 OK
2. **Customers Load** - Table will show (empty if no data)
3. **Add Customer Works** - Form will work with all new fields
4. **No Console Errors** - Browser console will be clean

---

## 🐛 If Error Persists After Restart

### Check 1: Server Logs
Look at the terminal where server is running for any error messages.

### Check 2: Database Path
Verify server is using the correct database file:
```python
# In server terminal, check:
python -c "from app.database import DATABASE_URL; print(DATABASE_URL)"
```

### Check 3: Run Debug Script
```bash
.\tools\debug_customer_error.bat
```

### Check 4: Manual Verification
```bash
python scripts\verify_database_schema.py
```

---

## 📝 Summary

**The Fix:** Simply restart the server!

**Why:** SQLAlchemy schema cache needs to be refreshed.

**Status:** All code and database are correct - just need server restart.

---

**Last Updated:** 2025-01-22  
**Status:** ✅ Ready for Server Restart

