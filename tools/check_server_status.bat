@echo off
echo ========================================
echo Checking Server Status
echo ========================================
echo.

echo Checking if port 8008 is in use...
netstat -ano | findstr :8008
echo.

echo Checking Python processes...
tasklist | findstr python
echo.

echo Checking if server is accessible...
curl -s http://127.0.0.1:8008 > nul
if %errorlevel% == 0 (
    echo [OK] Server is running on localhost
) else (
    echo [ERROR] Server is NOT running on localhost
)
echo.

pause

