@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo ========================================
echo Stopping Subscription SaaS Podman Containers
echo ========================================
echo.

REM Check if Podman Compose is available
podman compose version >nul 2>&1
if %errorlevel% equ 0 (
    echo Using Podman Compose...
    podman compose down
) else (
    REM Try podman-compose
    podman-compose --version >nul 2>&1
    if %errorlevel% equ 0 (
        echo Using podman-compose...
        podman-compose down
    ) else (
        echo [ERROR] Podman Compose not found!
        pause
        exit /b 1
    )
)

echo.
echo [SUCCESS] Containers stopped!
echo.
pause


