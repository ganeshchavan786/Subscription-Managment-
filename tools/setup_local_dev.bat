@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo ========================================
echo Setting Up Local Development Environment
echo ========================================
echo.

REM Check Python installation
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH!
    echo.
    echo Please install Python 3.11+ from:
    echo https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [SUCCESS] Python is installed!
python --version
echo.

REM Create virtual environment
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create virtual environment!
        pause
        exit /b 1
    )
    echo [SUCCESS] Virtual environment created!
) else (
    echo [INFO] Virtual environment already exists.
)

echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Installing dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies!
    pause
    exit /b 1
)

echo.
echo [SUCCESS] Dependencies installed!
echo.

REM Check Podman for Redis
podman --version >nul 2>&1
if %errorlevel% equ 0 (
    echo [INFO] Podman is installed. Redis can be started with Podman.
    echo.
    echo To start Redis:
    echo   podman run -d --name redis-dev -p 6379:6379 redis:7-alpine
    echo.
) else (
    echo [WARNING] Podman is not installed.
    echo.
    echo You can either:
    echo 1. Install Podman for Redis
    echo 2. Install Redis locally on Windows
    echo 3. Use Redis Cloud (free tier)
    echo.
)

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Start Redis (if not running):
echo    podman run -d --name redis-dev -p 6379:6379 redis:7-alpine
echo.
echo 2. Start development server:
echo    .\tools\start_local_dev.bat
echo.
echo 3. Start background worker (in separate terminal):
echo    .\tools\start_local_dev_worker.bat
echo.
echo 4. Access application:
echo    http://localhost:8008
echo.
pause

