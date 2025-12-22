@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo ========================================
echo Rebuild Podman Containers
echo ========================================
echo.
echo This will:
echo 1. Stop containers
echo 2. Rebuild images (with cache)
echo 3. Start containers
echo.
echo Press Ctrl+C to cancel, or
pause

echo.
echo Step 1: Stopping containers...
podman compose down
if %errorlevel% neq 0 (
    echo [WARNING] Some containers may not have stopped
)

echo.
echo Step 2: Rebuilding images (using cache)...
podman compose build
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Build failed!
    echo.
    echo If you see SSL errors, try:
    echo   podman compose build --no-cache
    echo.
    pause
    exit /b 1
)

echo.
echo Step 3: Starting containers...
podman compose up -d
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Failed to start containers!
    echo.
    echo Checking logs...
    podman compose logs
    pause
    exit /b 1
)

echo.
echo Step 4: Checking status...
podman compose ps

echo.
echo Step 5: Waiting for services to start...
timeout /t 5 /nobreak >nul

echo.
echo ========================================
echo Rebuild Complete!
echo ========================================
echo.
echo Application: http://localhost:8008
echo API Docs: http://localhost:8008/docs
echo.
echo To view logs: podman compose logs -f
echo To view web logs: podman compose logs -f web
echo To stop: podman compose down
echo.
pause

