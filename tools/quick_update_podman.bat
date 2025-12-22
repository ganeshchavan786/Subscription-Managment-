@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo ========================================
echo Quick Update - Podman Containers
echo ========================================
echo.
echo This will:
echo 1. Stop containers
echo 2. Rebuild images
echo 3. Start containers
echo.
echo Press Ctrl+C to cancel, or
pause

echo.
echo Starting update...
podman compose down && podman compose build --no-cache && podman compose up -d

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo Update Successful!
    echo ========================================
    echo.
    podman compose ps
    echo.
    echo Application: http://localhost:8008
) else (
    echo.
    echo ========================================
    echo Update Failed!
    echo ========================================
    echo.
    echo Please check the errors above.
    echo.
    pause
    exit /b 1
)

pause

