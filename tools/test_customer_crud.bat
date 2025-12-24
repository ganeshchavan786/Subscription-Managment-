@echo off
chcp 65001 >nul
echo ========================================
echo Customer CRUD Comprehensive Test
echo ========================================
echo.

REM Check if server is running
echo [1/3] Checking if server is running...
curl -s http://localhost:8009/api/health >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Server is not running on port 8009
    echo Please start the server first: .\tools\start_local_dev.bat
    pause
    exit /b 1
)
echo [OK] Server is running

REM Run migration first
echo.
echo [2/3] Running database migration...
python scripts\migrate_customer_fields.py
if errorlevel 1 (
    echo [ERROR] Migration failed
    pause
    exit /b 1
)
echo [OK] Migration completed

REM Run comprehensive test
echo.
echo [3/3] Running comprehensive CRUD test...
echo This will test: 25 Create, 25 Update, 5 Delete operations
echo.
python scripts\test_customer_crud_comprehensive.py

echo.
echo ========================================
echo Test completed
echo ========================================
pause

