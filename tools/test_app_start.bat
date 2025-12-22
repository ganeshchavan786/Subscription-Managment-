@echo off
REM Test Application Startup with Rate Limiting
REM Checks if application starts without errors

echo ========================================
echo Testing Application Startup
echo ========================================
echo.

cd /d "%~dp0.."

echo [1/3] Checking dependencies...
python -c "import slowapi; print('[OK] slowapi installed')" 2>nul
if errorlevel 1 (
    echo [ERROR] slowapi not installed
    echo Installing slowapi...
    pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org slowapi==0.1.9
    if errorlevel 1 (
        echo [ERROR] Failed to install slowapi
        pause
        exit /b 1
    )
)

echo [2/3] Testing application import...
python -c "from app.main import app; print('[OK] Application imported successfully')" 2>nul
if errorlevel 1 (
    echo [ERROR] Application import failed
    echo.
    echo Checking for errors...
    python -c "from app.main import app" 2>&1
    pause
    exit /b 1
)

echo [3/3] Testing rate limiting configuration...
python -c "from app.middleware.rate_limit import limiter, RATE_LIMITS; print('[OK] Rate limiting configured'); print(f'[OK] {len(RATE_LIMITS)} rate limits active')" 2>nul
if errorlevel 1 (
    echo [ERROR] Rate limiting configuration failed
    pause
    exit /b 1
)

echo.
echo ========================================
echo [SUCCESS] Application is ready!
echo ========================================
echo.
echo Rate Limiting Status:
python -c "from app.middleware.rate_limit import RATE_LIMITS; [print(f'  - {k}: {v}') for k, v in RATE_LIMITS.items()]"
echo.
echo You can now start the application:
echo   .\tools\start_local_dev.bat
echo.
pause

