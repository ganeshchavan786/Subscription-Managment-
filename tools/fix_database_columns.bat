@echo off
chcp 65001 >nul
echo ========================================
echo Fix Database Columns - Customer Table
echo ========================================
echo.

echo [1/2] Running migration script...
python "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas\scripts\migrate_customer_fields.py"
if errorlevel 1 (
    echo [ERROR] Migration failed
    pause
    exit /b 1
)

echo.
echo [2/2] Verifying database...
python -c "import sqlite3; conn = sqlite3.connect('subscription_saas.db'); cursor = conn.cursor(); cursor.execute('PRAGMA table_info(customers)'); cols = [row[1] for row in cursor.fetchall()]; print(f'Total columns: {len(cols)}'); new_cols = ['company_name', 'contact_person', 'city', 'state', 'pincode', 'customer_type', 'gst_number', 'alternate_email', 'alternate_phone', 'customer_tier']; missing = [c for c in new_cols if c not in cols]; print('Missing columns:', missing if missing else 'None - All columns present!'); conn.close()"

echo.
echo ========================================
echo Migration completed!
echo ========================================
echo.
echo IMPORTANT: Restart your server now!
echo Press any key to continue...
pause >nul

