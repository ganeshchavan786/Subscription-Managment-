@echo off
REM Test Rate Limiting Implementation
REM Checks if rate limiting is properly configured

echo ========================================
echo Testing Rate Limiting Implementation
echo ========================================
echo.

cd /d "%~dp0.."

echo [1/5] Testing Python imports...
python -c "from app.middleware.rate_limit import limiter, RATE_LIMITS; print('[OK] Rate limiter imported')" 2>nul
if errorlevel 1 (
    echo [ERROR] Rate limiter import failed
    echo Solution: Install slowapi - pip install slowapi==0.1.9
    pause
    exit /b 1
)

echo [2/5] Testing application import...
python -c "from app.main import app; print('[OK] Application imported')" 2>nul
if errorlevel 1 (
    echo [ERROR] Application import failed
    pause
    exit /b 1
)

echo [3/5] Testing auth controller...
python -c "from app.controllers.auth_controller import router; print('[OK] Auth controller imported')" 2>nul
if errorlevel 1 (
    echo [ERROR] Auth controller import failed
    pause
    exit /b 1
)

echo [4/5] Running comprehensive test...
python security_implementation\phase1_rate_limiting\test_rate_limiting.py
if errorlevel 1 (
    echo ❌ Error: Comprehensive test failed
    pause
    exit /b 1
)

echo.
echo [5/5] Checking rate limit configuration...
python -c "from app.middleware.rate_limit import RATE_LIMITS; print('[OK] Rate limits:'); [print(f'   - {k}: {v}') for k, v in RATE_LIMITS.items()]"

echo.
echo ========================================
echo [SUCCESS] ALL TESTS PASSED!
echo ========================================
echo.
echo Next Steps:
echo    1. Start application: .\tools\start_local_dev.bat
echo    2. Test login rate limit (5 wrong attempts)
echo    3. Test registration rate limit (3 attempts)
echo.
pause

