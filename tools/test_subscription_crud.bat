@echo off
chcp 65001 >nul
echo ========================================
echo Subscription CRUD Comprehensive Test
echo ========================================
echo.

cd /d "%~dp0.."

python scripts\test_subscription_crud_comprehensive.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================
    echo ✅ All tests passed!
    echo ========================================
) else (
    echo.
    echo ========================================
    echo ❌ Some tests failed!
    echo ========================================
)

pause

