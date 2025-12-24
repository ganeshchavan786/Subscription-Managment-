@echo off
chcp 65001 >nul
echo ========================================
echo Subscription 500 Error Debug Script
echo ========================================
echo.

cd /d "%~dp0.."

python scripts\debug_subscription_error.py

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

