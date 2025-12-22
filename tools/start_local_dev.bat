@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo ========================================
echo Starting Local Development Environment
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo [INFO] Virtual environment not found!
    echo.
    echo Creating virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create virtual environment!
        echo Please install Python 3.11+ first.
        pause
        exit /b 1
    )
    echo [SUCCESS] Virtual environment created!
    echo.
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Installing/updating dependencies...
pip install -q -r requirements.txt
if %errorlevel% neq 0 (
    echo [WARNING] Some dependencies may not have installed correctly
)

echo.
echo Checking Redis connection...
python -c "import redis; r = redis.Redis(host='localhost', port=6379, decode_responses=True); r.ping()" 2>nul
if %errorlevel% neq 0 (
    echo [WARNING] Redis is not running!
    echo.
    echo Starting Redis with Podman...
    podman run -d --name redis-dev -p 6379:6379 redis:7-alpine 2>nul
    if %errorlevel% equ 0 (
        echo [SUCCESS] Redis started!
        timeout /t 2 /nobreak >nul
    ) else (
        echo [ERROR] Failed to start Redis!
        echo.
        echo Please start Redis manually:
        echo   podman run -d --name redis-dev -p 6379:6379 redis:7-alpine
        echo.
        echo Or install Redis locally.
        echo.
    )
)

echo.
echo ========================================
echo Starting Development Server
echo ========================================
echo.
echo Server will be accessible at:
echo   - Local: http://127.0.0.1:8008
echo   - Network: http://localhost:8008
echo.
echo NOTE: If Podman is running on port 8008, use:
echo   .\tools\start_local_dev_port_8009.bat (runs on port 8009)
echo.
echo Press Ctrl+C to stop the server
echo.
echo ========================================
echo.

REM Stop any existing server on port 8008
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8008') do (
    echo Stopping existing server on port 8008...
    taskkill /PID %%a /F >nul 2>&1
)

timeout /t 2 /nobreak >nul

REM Start server with hot-reload
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload

pause

