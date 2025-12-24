@echo off
chcp 65001 >nul
echo ========================================
echo Product CRUD Comprehensive Test
echo ========================================
echo.

cd /d "%~dp0.."

python scripts\test_product_crud_comprehensive.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================
    echo ✅ Test completed successfully!
    echo ========================================
) else (
    echo.
    echo ========================================
    echo ❌ Test failed!
    echo ========================================
)

pause

