@echo off
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."

echo ========================================
echo Starting Subscription SaaS with Podman
echo ========================================
echo.

REM Check if Podman is available
podman --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Podman is not installed or not in PATH
    echo.
    echo Please install Podman Desktop first:
    echo https://podman-desktop.io/
    echo.
    pause
    exit /b 1
)

echo [SUCCESS] Podman is installed!
echo.

REM Check if Podman Compose is available
podman compose version >nul 2>&1
if %errorlevel% equ 0 (
    echo Using Podman Compose...
    echo.
    echo Building and starting containers...
    podman compose up -d --build
    if %errorlevel% neq 0 (
        echo.
        echo [ERROR] Failed to start containers
        echo.
        echo Checking logs...
        podman compose logs
        pause
        exit /b 1
    )
    
    echo.
    echo [SUCCESS] Containers started!
    echo.
    echo Checking status...
    podman compose ps
    echo.
    echo ========================================
    echo Application is running!
    echo ========================================
    echo.
    echo Access at: http://localhost:8008
    echo API Docs: http://localhost:8008/docs
    echo.
    echo To view logs: podman compose logs -f
    echo To stop: podman compose down
    echo.
) else (
    REM Try podman-compose (separate tool)
    podman-compose --version >nul 2>&1
    if %errorlevel% equ 0 (
        echo Using podman-compose...
        echo.
        echo Building and starting containers...
        podman-compose up -d --build
        if %errorlevel% neq 0 (
            echo.
            echo [ERROR] Failed to start containers
            echo.
            echo Checking logs...
            podman-compose logs
            pause
            exit /b 1
        )
        
        echo.
        echo [SUCCESS] Containers started!
        echo.
        echo Checking status...
        podman-compose ps
        echo.
        echo ========================================
        echo Application is running!
        echo ========================================
        echo.
        echo Access at: http://localhost:8008
        echo API Docs: http://localhost:8008/docs
        echo.
        echo To view logs: podman-compose logs -f
        echo To stop: podman-compose down
        echo.
    ) else (
        echo [ERROR] Podman Compose not found!
        echo.
        echo Installing podman-compose...
        pip install podman-compose
        if %errorlevel% neq 0 (
            echo [ERROR] Failed to install podman-compose
            echo.
            echo Please install manually:
            echo pip install podman-compose
            echo.
            pause
            exit /b 1
        )
        
        echo [SUCCESS] podman-compose installed!
        echo.
        echo Retrying...
        podman-compose up -d --build
        if %errorlevel% neq 0 (
            echo.
            echo [ERROR] Failed to start containers
            pause
            exit /b 1
        )
        
        echo.
        echo [SUCCESS] Containers started!
        echo.
        podman-compose ps
        echo.
        echo ========================================
        echo Application is running!
        echo ========================================
        echo.
        echo Access at: http://localhost:8008
        echo API Docs: http://localhost:8008/docs
        echo.
    )
)

pause


