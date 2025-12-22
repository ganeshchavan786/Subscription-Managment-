@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo ========================================
echo Viewing Podman Logs
echo ========================================
echo.

REM Check if Podman Compose is available
podman compose version >nul 2>&1
if %errorlevel% equ 0 (
    echo Using Podman Compose...
    echo.
    if "%1"=="" (
        echo Showing logs for all services (Press Ctrl+C to exit)...
        podman compose logs -f
    ) else (
        echo Showing logs for %1 service (Press Ctrl+C to exit)...
        podman compose logs -f %1
    )
) else (
    REM Try podman-compose
    podman-compose --version >nul 2>&1
    if %errorlevel% equ 0 (
        echo Using podman-compose...
        echo.
        if "%1"=="" (
            echo Showing logs for all services (Press Ctrl+C to exit)...
            podman-compose logs -f
        ) else (
            echo Showing logs for %1 service (Press Ctrl+C to exit)...
            podman-compose logs -f %1
        )
    ) else (
        echo [ERROR] Podman Compose not found!
        pause
        exit /b 1
    )
)


