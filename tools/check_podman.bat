@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo ========================================
echo Podman Installation Check
echo ========================================
echo.

echo Checking Podman installation...
podman --version 2>nul
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Podman is not installed or not in PATH
    echo.
    echo Please:
    echo 1. Install Podman Desktop from: https://podman-desktop.io/
    echo 2. OR Install Podman from: https://podman.io/getting-started/installation
    echo 3. Restart PowerShell/CMD after installation
    echo.
    pause
    exit /b 1
)

echo.
echo [SUCCESS] Podman is installed!
echo.

echo Checking Podman Compose...
podman compose version 2>nul
if %errorlevel% neq 0 (
    echo [WARNING] Podman Compose not found, trying podman-compose...
    podman-compose --version 2>nul
    if %errorlevel% neq 0 (
        echo [ERROR] Podman Compose not found
        echo.
        echo Installing podman-compose...
        pip install podman-compose
        if %errorlevel% neq 0 (
            echo [ERROR] Failed to install podman-compose
            echo Please install manually: pip install podman-compose
            pause
            exit /b 1
        )
        echo [SUCCESS] podman-compose installed
    ) else (
        echo [SUCCESS] podman-compose found
    )
) else (
    echo [SUCCESS] Podman Compose found
)

echo.
echo Checking Podman status...
podman ps 2>nul
if %errorlevel% neq 0 (
    echo.
    echo [WARNING] Podman might not be running
    echo (Podman doesn't need a daemon, but check if it's properly configured)
    echo.
)

echo.
echo [SUCCESS] Podman is ready!
echo.
echo Current containers:
podman ps
echo.
echo ========================================
echo Podman is ready to use!
echo ========================================
echo.
pause


