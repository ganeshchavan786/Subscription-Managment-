@echo off
echo ========================================
echo Starting Subscription SaaS in Docker
echo ========================================
echo.

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker is not running. Please start Docker Desktop first.
    pause
    exit /b 1
)

echo Building and starting all services...
echo.

REM Build and start all services in detached mode
docker-compose up -d --build

if errorlevel 1 (
    echo.
    echo ERROR: Failed to start Docker containers.
    echo Please check the error messages above.
    pause
    exit /b 1
)

echo.
echo ========================================
echo Docker containers started successfully!
echo ========================================
echo.
echo Application is running at: http://localhost:8009
echo.
echo To view logs: docker-compose logs -f
echo To stop: docker-compose down
echo.
pause

