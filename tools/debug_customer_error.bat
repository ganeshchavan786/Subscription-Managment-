@echo off
chcp 65001 >nul
echo ========================================
echo Debug Customer 500 Error
echo ========================================
echo.

echo [1/4] Checking database file...
if exist "subscription_saas.db" (
    echo [OK] Database file exists
) else (
    echo [ERROR] Database file not found!
    pause
    exit /b 1
)

echo.
echo [2/4] Verifying database schema...
python "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas\scripts\verify_database_schema.py"
if errorlevel 1 (
    echo [ERROR] Schema verification failed
    pause
    exit /b 1
)

echo.
echo [3/4] Checking Python imports...
python -c "import sys; sys.path.insert(0, 'D:\\Project\\Katara Dental\\TDL\\Pramit\\SubscriptionSaas'); from app.models.customer import Customer; print('[OK] Customer model imports successfully')"
if errorlevel 1 (
    echo [ERROR] Import failed
    pause
    exit /b 1
)

echo.
echo [4/4] Testing database query...
python -c "import sys; sys.path.insert(0, 'D:\\Project\\Katara Dental\\TDL\\Pramit\\SubscriptionSaas'); from app.database import SessionLocal; from app.models.customer import Customer; db = SessionLocal(); customers = db.query(Customer).limit(1).all(); print(f'[OK] Query successful! Found {len(customers)} customers'); db.close()"
if errorlevel 1 (
    echo [ERROR] Query test failed - This is the actual error!
    echo.
    echo SOLUTION: Server needs to be restarted to pick up new schema
    pause
    exit /b 1
)

echo.
echo ========================================
echo All checks passed!
echo ========================================
echo.
echo IMPORTANT: If server is still showing 500 error:
echo 1. Stop the server (Ctrl+C)
echo 2. Restart: .\tools\start_local_dev.bat
echo 3. Refresh browser
echo.
pause

