@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo Starting Subscription SaaS Application...
echo.
echo Make sure you have activated your virtual environment!
echo.
uvicorn app.main:app --reload --host 0.0.0.0 --port 8008
pause

