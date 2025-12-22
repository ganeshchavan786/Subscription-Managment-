@echo off
echo ========================================
echo Restarting Subscription SaaS Server
echo ========================================
echo.

echo Stopping any existing server on port 8008...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8008') do (
    echo Killing process %%a
    taskkill /PID %%a /F >nul 2>&1
)
echo.

echo Waiting 2 seconds...
timeout /t 2 /nobreak >nul
echo.

echo Starting server on 0.0.0.0:8008 (Network Access)...
echo.
echo Server will be accessible from:
echo   - Local: http://127.0.0.1:8008
echo   - Network: http://192.168.0.149:8008
echo.

REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo.
echo ========================================
echo IMPORTANT: Check the output below
echo ========================================
echo.
echo You should see: "Uvicorn running on http://0.0.0.0:8008"
echo NOT: "Uvicorn running on http://127.0.0.1:8008"
echo.

python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload

pause

