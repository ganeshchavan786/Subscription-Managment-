@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo ========================================
echo Viewing Docker Logs
echo ========================================
echo.

REM Check if Docker Compose V2 is available
docker compose version >nul 2>&1
if %errorlevel% equ 0 (
    echo Using Docker Compose V2...
    echo.
    if "%1"=="" (
        echo Showing logs for all services (Press Ctrl+C to exit)...
        docker compose logs -f
    ) else (
        echo Showing logs for %1 service (Press Ctrl+C to exit)...
        docker compose logs -f %1
    )
) else (
    REM Try Docker Compose V1
    docker-compose --version >nul 2>&1
    if %errorlevel% equ 0 (
        echo Using Docker Compose V1...
        echo.
        if "%1"=="" (
            echo Showing logs for all services (Press Ctrl+C to exit)...
            docker-compose logs -f
        ) else (
            echo Showing logs for %1 service (Press Ctrl+C to exit)...
            docker-compose logs -f %1
        )
    ) else (
        echo [ERROR] Docker Compose not found!
        pause
        exit /b 1
    )
)


