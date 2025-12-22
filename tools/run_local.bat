@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo Starting Subscription SaaS on Localhost only...
echo.

REM Use 127.0.0.1 for local access only
REM Accessible only from: http://127.0.0.1:8008 or http://localhost:8008

python -m uvicorn app.main:app --host 127.0.0.1 --port 8008 --reload

pause

