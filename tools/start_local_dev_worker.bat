@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo ========================================
echo Starting Background Worker (Local Dev)
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found!
    echo.
    echo Please run start_local_dev.bat first to create virtual environment.
    pause
    exit /b 1
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Checking Redis connection...
python -c "import redis; r = redis.Redis(host='localhost', port=6379, decode_responses=True); r.ping()" 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Redis is not running!
    echo.
    echo Please start Redis first:
    echo   podman run -d --name redis-dev -p 6379:6379 redis:7-alpine
    echo.
    echo Or run start_local_dev.bat which will start Redis automatically.
    pause
    exit /b 1
)

echo [SUCCESS] Redis is running!
echo.
echo ========================================
echo Starting Background Worker
echo ========================================
echo.
echo Worker will process background jobs from Redis queue.
echo Press Ctrl+C to stop the worker.
echo.
echo ========================================
echo.

REM Start worker
python -m app.workers.job_worker

pause

