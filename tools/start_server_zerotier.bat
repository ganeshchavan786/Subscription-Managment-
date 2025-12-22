@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo ========================================
echo Starting Server for ZeroTier VPN Access
echo ========================================
echo.

echo Stopping any existing server on port 8008...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8008') do (
    echo Killing process %%a
    taskkill /PID %%a /F >nul 2>&1
)

timeout /t 2 /nobreak >nul
echo.

echo Starting server on 0.0.0.0:8008 (All Networks)...
echo.
echo Server will be accessible from:
echo   - Local: http://127.0.0.1:8008
echo   - Wi-Fi Network: http://192.168.0.149:8008
echo   - ZeroTier VPN: http://10.121.15.66:8008
echo.
echo IMPORTANT: Make sure ZeroTier is connected!
echo.

cd /d "%~dp0"
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload

pause

