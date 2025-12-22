@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo ========================================
echo Stopping Subscription SaaS Docker Containers
echo ========================================
echo.

REM Check if Docker Compose V2 is available
docker compose version >nul 2>&1
if %errorlevel% equ 0 (
    echo Using Docker Compose V2...
    docker compose down
) else (
    REM Try Docker Compose V1
    docker-compose --version >nul 2>&1
    if %errorlevel% equ 0 (
        echo Using Docker Compose V1...
        docker-compose down
    ) else (
        echo [ERROR] Docker Compose not found!
        pause
        exit /b 1
    )
)

echo.
echo [SUCCESS] Containers stopped!
echo.
pause


