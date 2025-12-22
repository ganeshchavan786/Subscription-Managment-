@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo ========================================
echo Starting Subscription SaaS with Docker
echo ========================================
echo.

REM Check if Docker is available
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker is not installed or not in PATH
    echo.
    echo Please install Docker Desktop first:
    echo https://www.docker.com/products/docker-desktop
    echo.
    pause
    exit /b 1
)

echo Checking Docker Desktop status...
docker ps >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker Desktop is not running!
    echo.
    echo Please:
    echo 1. Open Docker Desktop
    echo 2. Wait for it to start
    echo 3. Run this script again
    echo.
    pause
    exit /b 1
)

echo [SUCCESS] Docker Desktop is running!
echo.

REM Check if Docker Compose V2 is available
docker compose version >nul 2>&1
if %errorlevel% equ 0 (
    echo Using Docker Compose V2...
    echo.
    echo Building and starting containers...
    docker compose up -d --build
    if %errorlevel% neq 0 (
        echo.
        echo [ERROR] Failed to start containers
        echo.
        echo Checking logs...
        docker compose logs
        pause
        exit /b 1
    )
    
    echo.
    echo [SUCCESS] Containers started!
    echo.
    echo Checking status...
    docker compose ps
    echo.
    echo ========================================
    echo Application is running!
    echo ========================================
    echo.
    echo Access at: http://localhost:8008
    echo API Docs: http://localhost:8008/docs
    echo.
    echo To view logs: docker compose logs -f
    echo To stop: docker compose down
    echo.
) else (
    REM Try Docker Compose V1
    docker-compose --version >nul 2>&1
    if %errorlevel% equ 0 (
        echo Using Docker Compose V1...
        echo.
        echo Building and starting containers...
        docker-compose up -d --build
        if %errorlevel% neq 0 (
            echo.
            echo [ERROR] Failed to start containers
            echo.
            echo Checking logs...
            docker-compose logs
            pause
            exit /b 1
        )
        
        echo.
        echo [SUCCESS] Containers started!
        echo.
        echo Checking status...
        docker-compose ps
        echo.
        echo ========================================
        echo Application is running!
        echo ========================================
        echo.
        echo Access at: http://localhost:8008
        echo API Docs: http://localhost:8008/docs
        echo.
        echo To view logs: docker-compose logs -f
        echo To stop: docker-compose down
        echo.
    ) else (
        echo [ERROR] Docker Compose not found!
        echo.
        echo Please install Docker Desktop which includes Docker Compose
        echo.
        pause
        exit /b 1
    )
)

pause


