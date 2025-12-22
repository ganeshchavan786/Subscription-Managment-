@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008
