# Database Fix - 500 Internal Server Error

## Problem
Getting `500 Internal Server Error` when trying to load customers:
```
GET http://localhost:5001/api/customers/ 500 (Internal Server Error)
```

## Root Cause
The customers table didn't exist in the database, or was missing the new fields that were added to the Customer model.

## Solution
Run the database initialization script to create/update all tables:

```bash
python scripts\init_database.py
```

## What Was Fixed

1. **Created `scripts/init_database.py`** - Script to initialize database with all models
2. **Updated `app/controllers/customer_controller.py`** - Added error handling for better debugging
3. **Database initialized** - All tables created with new fields

## Verification

After running the script, you should see:
```
✅ Customers table verified
📊 Customers table has 18 columns
Columns: id, name, email, phone, address, is_active, created_at, updated_at, 
         company_name, contact_person, city, state, pincode, customer_type, 
         gst_number, alternate_email, alternate_phone, customer_tier
✅ All new fields are present!
```

## New Fields Added

All 10 high priority fields are now in the database:
1. `company_name` - VARCHAR(100)
2. `contact_person` - VARCHAR(100)
3. `city` - VARCHAR(50)
4. `state` - VARCHAR(50)
5. `pincode` - VARCHAR(10)
6. `customer_type` - VARCHAR(20) DEFAULT 'Individual'
7. `gst_number` - VARCHAR(15)
8. `alternate_email` - VARCHAR(100)
9. `alternate_phone` - VARCHAR(20)
10. `customer_tier` - VARCHAR(20) DEFAULT 'Standard'

## Next Steps

1. **Restart the server** if it's running
2. **Test the customers page** - Should load without errors now
3. **Try adding a customer** - All new fields should work

## Files Modified

- `scripts/init_database.py` - New database initialization script
- `app/controllers/customer_controller.py` - Added error handling

---

**Status**: ✅ **FIXED**  
**Date**: 2025-01-22

