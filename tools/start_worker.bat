@echo off
echo ========================================
echo Starting SubscriptionSaas Job Worker
echo ========================================
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."
python app\workers\job_worker.py
pause

