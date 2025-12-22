@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo ========================================
echo Starting Local Development Server (Port 8009)
echo ========================================
echo.
echo This will run on port 8009 to avoid conflict with Podman (port 8008)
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
    echo [INFO] Redis is not running locally, but Podman Redis should be available.
    echo.
)

echo.
echo ========================================
echo Starting Development Server on Port 8009
echo ========================================
echo.
echo Server will be accessible at:
echo   - Local: http://127.0.0.1:8009
echo   - Network: http://localhost:8009
echo.
echo Podman containers running on port 8008:
echo   - http://localhost:8008
echo.
echo Press Ctrl+C to stop the server
echo.
echo ========================================
echo.

REM Stop any existing server on port 8009
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8009') do (
    echo Stopping existing server on port 8009...
    taskkill /PID %%a /F >nul 2>&1
)

timeout /t 2 /nobreak >nul

REM Start server with hot-reload on port 8009
python -m uvicorn app.main:app --host 0.0.0.0 --port 8009 --reload

pause

