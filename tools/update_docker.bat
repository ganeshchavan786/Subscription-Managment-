@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo ========================================
echo Updating Docker Containers
echo ========================================
echo.

echo Step 1: Stopping containers...
docker compose down
if %errorlevel% neq 0 (
    echo [WARNING] Some containers may not have stopped
)

echo.
echo Step 2: Rebuilding images (this may take a few minutes)...
docker compose build --no-cache
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Build failed!
    echo.
    echo Please check:
    echo 1. requirements.txt syntax is correct
    echo 2. Dockerfile is valid
    echo 3. All dependencies are available
    echo.
    pause
    exit /b 1
)

echo.
echo Step 3: Starting containers...
docker compose up -d
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Failed to start containers!
    echo.
    echo Checking logs...
    docker compose logs
    pause
    exit /b 1
)

echo.
echo Step 4: Checking status...
docker compose ps

echo.
echo Step 5: Waiting for services to start...
timeout /t 5 /nobreak >nul

echo.
echo ========================================
echo Update Complete!
echo ========================================
echo.
echo Application: http://localhost:8008
echo API Docs: http://localhost:8008/docs
echo.
echo To view logs: docker compose logs -f
echo To view web logs: docker compose logs -f web
echo To stop: docker compose down
echo.
pause

