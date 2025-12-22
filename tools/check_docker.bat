@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo ========================================
echo Docker Installation Check
echo ========================================
echo.

echo Checking Docker installation...
docker --version 2>nul
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Docker is not installed or not in PATH
    echo.
    echo Please:
    echo 1. Install Docker Desktop from: https://www.docker.com/products/docker-desktop
    echo 2. Start Docker Desktop
    echo 3. Wait for Docker to start (check system tray)
    echo 4. Restart PowerShell/CMD after installation
    echo.
    pause
    exit /b 1
)

echo.
echo [SUCCESS] Docker is installed!
echo.

echo Checking Docker Compose...
docker compose version 2>nul
if %errorlevel% neq 0 (
    echo [WARNING] Docker Compose V2 not found, trying V1...
    docker-compose --version 2>nul
    if %errorlevel% neq 0 (
        echo [ERROR] Docker Compose not found
        pause
        exit /b 1
    )
    echo [SUCCESS] Docker Compose V1 found
) else (
    echo [SUCCESS] Docker Compose V2 found
)

echo.
echo Checking if Docker Desktop is running...
docker ps 2>nul
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Docker Desktop is not running!
    echo.
    echo Please:
    echo 1. Open Docker Desktop
    echo 2. Wait for it to start (check system tray icon)
    echo 3. Run this script again
    echo.
    pause
    exit /b 1
)

echo.
echo [SUCCESS] Docker Desktop is running!
echo.
echo Current containers:
docker ps
echo.
echo ========================================
echo Docker is ready to use!
echo ========================================
echo.
pause


