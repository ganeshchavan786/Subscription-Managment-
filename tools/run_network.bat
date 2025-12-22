@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo Starting Subscription SaaS on Network...
echo.

REM Use 0.0.0.0 to bind to all network interfaces
REM This allows access from:
REM - Same machine: http://127.0.0.1:8008 or http://localhost:8008
REM - Local network: http://192.168.0.149:8008 (your Wi-Fi IP)
REM - Other devices on same network: http://192.168.0.149:8008

python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload

pause

