# CSV Import Guide

## Overview
This guide explains how to import Customers, Products, and Subscriptions using CSV files.

## CSV File Format

### Customers Import

**Required Columns:**
- `name` - Customer name (text)
- `email` - Customer email (must be unique, valid email format)

**Optional Columns:**
- `phone` - Phone number (text)
- `address` - Address (text)
- `is_active` - Active status (true/false, yes/no, 1/0) - Default: true

**Example CSV:**
```csv
name,email,phone,address,is_active
John Doe,john@example.com,1234567890,123 Main St,true
Jane Smith,jane@example.com,9876543210,456 Oak Ave,true
```

### Products Import

**Required Columns:**
- `name` - Product name (text)
- `price` - Price in ₹ (number, must be positive)
- `billing_cycle` - Billing cycle (monthly/quarterly/yearly)

**Optional Columns:**
- `description` - Product description (text)
- `is_active` - Active status (true/false, yes/no, 1/0) - Default: true

**Example CSV:**
```csv
name,price,billing_cycle,description,is_active
Basic Plan,999.00,monthly,Basic subscription plan,true
Premium Plan,2999.00,monthly,Premium subscription plan,true
Annual Plan,9999.00,yearly,Annual subscription plan,true
```

### Subscriptions Import

**Required Columns (one of the following):**
- `customer_email` - Customer email (must exist in database) OR
- `customer_id` - Customer ID (must exist in database)

**Required Columns (one of the following):**
- `product_name` - Product name (must exist in database) OR
- `product_id` - Product ID (must exist in database)

**Optional Columns:**
- `amount` - Subscription amount (number, defaults to product price)
- `status` - Status (active/cancelled/expired/suspended) - Default: active
- `start_date` - Start date (YYYY-MM-DD or DD-MM-YYYY format)
- `end_date` - End date (YYYY-MM-DD or DD-MM-YYYY format)

**Example CSV:**
```csv
customer_email,product_name,amount,status,start_date,end_date
john@example.com,Basic Plan,999.00,active,2025-01-01,2025-12-31
jane@example.com,Premium Plan,2999.00,active,2025-01-01,2025-12-31
```

## Import Process

1. **Prepare CSV File:**
   - Use UTF-8 encoding
   - Include header row with column names
   - Ensure data matches the format requirements

2. **Upload File:**
   - Click "📥 Import CSV" button on the respective page
   - Select your CSV file
   - Click "Import"

3. **Review Results:**
   - Success message shows number of records imported
   - If errors occur, an error report will be displayed
   - Error report shows row numbers and specific error messages

## Error Handling

### Common Errors:

1. **Missing Required Fields:**
   - Error: "Name is required", "Email is required", etc.
   - Solution: Ensure all required columns are present and have values

2. **Invalid Email Format:**
   - Error: "Invalid email format"
   - Solution: Check email addresses are in valid format (user@domain.com)

3. **Duplicate Records:**
   - Error: "Customer with email 'xxx' already exists"
   - Solution: Remove duplicates or update existing records manually

4. **Invalid Data Types:**
   - Error: "Invalid price format", "Invalid amount format"
   - Solution: Ensure numeric fields contain only numbers

5. **Reference Errors:**
   - Error: "Customer with email 'xxx' not found"
   - Solution: Import customers/products first before importing subscriptions

6. **Date Format Errors:**
   - Error: "Invalid start_date format"
   - Solution: Use YYYY-MM-DD or DD-MM-YYYY format

## Logging

All import operations are logged in the Activity Logs:
- **Success:** Logged as INFO level
- **Partial Success:** Logged as WARNING level (some records failed)
- **Complete Failure:** Logged as ERROR level

Logs include:
- User who performed the import
- File name
- Number of successful/failed imports
- Error details (first 10 errors)

## Best Practices

1. **Test with Small Files First:**
   - Start with 5-10 records to verify format
   - Check error report for any issues

2. **Validate Data Before Import:**
   - Check for duplicate emails/names
   - Verify numeric fields are valid
   - Ensure dates are in correct format

3. **Import in Order:**
   - Import Customers first
   - Then Products
   - Finally Subscriptions (requires customers and products)

4. **Keep Backup:**
   - Always keep a backup of your CSV files
   - Review error reports carefully

5. **Fix Errors and Re-import:**
   - Fix errors in CSV file
   - Re-import only failed rows (or entire file)

## Error Report Display

When errors occur during import:
- A yellow error report box appears at the top of the page
- Shows summary: X successful, Y errors out of Z rows
- Displays a table with:
  - Row number (CSV row number)
  - Error messages (comma-separated list of errors for that row)

You can close the error report by clicking the × button.

