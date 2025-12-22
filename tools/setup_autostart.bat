@echo off
echo ========================================
echo Setting up Auto-Start for Subscription SaaS
echo ========================================
echo.

REM Get project root directory (parent of tools folder)
set SCRIPT_DIR=%~dp0..
set PYTHON_SCRIPT=%SCRIPT_DIR%\app\main.py
set START_SCRIPT=%~dp0start_server_auto.bat

echo Creating startup script...
echo.

REM Create startup script
(
echo @echo off
echo cd /d "%SCRIPT_DIR%"
echo REM Project root directory
echo python -m uvicorn app.main:app --host 0.0.0.0 --port 8008
) > "%START_SCRIPT%"

echo Startup script created: %START_SCRIPT%
echo.

echo ========================================
echo Choose Auto-Start Method:
echo ========================================
echo.
echo 1. Task Scheduler (Recommended - Runs in background, System boot)
echo 2. Startup Folder (Runs when user logs in, Simple)
echo 3. Windows Service (Advanced - Requires NSSM)
echo.
echo Note: For Task Scheduler, run this script as Administrator!
echo.
set /p choice="Enter choice (1/2/3): "

if "%choice%"=="1" goto task_scheduler
if "%choice%"=="2" goto startup_folder
if "%choice%"=="3" goto windows_service
goto end

:task_scheduler
echo.
echo Setting up Task Scheduler...
echo.
echo Creating task to run on system startup...
schtasks /create /tn "SubscriptionSaaS" /tr "\"%START_SCRIPT%\"" /sc onstart /ru SYSTEM /rl HIGHEST /f
if %errorlevel% == 0 (
    echo [OK] Task Scheduler setup complete!
    echo.
    echo Server will start automatically on system boot.
    echo Task will run in background (no window).
    echo.
    echo To verify: Open Task Scheduler and find "SubscriptionSaaS"
) else (
    echo [ERROR] Failed to create task.
    echo.
    echo Please run this script as Administrator!
    echo Right-click -> Run as administrator
)
goto end

:startup_folder
echo.
echo Setting up Startup Folder...
echo.
set STARTUP_FOLDER=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup
copy "%START_SCRIPT%" "%STARTUP_FOLDER%\SubscriptionSaaS.bat" >nul
if %errorlevel% == 0 (
    echo [OK] Startup folder setup complete!
    echo Server will start automatically when you log in.
) else (
    echo [ERROR] Failed to copy to startup folder.
)
goto end

:windows_service
echo.
echo Windows Service setup requires additional tools.
echo Please see: docs/AUTO_START_GUIDE.md
goto end

:end
echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To remove auto-start:
echo   Task Scheduler: schtasks /delete /tn "SubscriptionSaaS" /f
echo   Startup Folder: Delete SubscriptionSaaS.bat from Startup folder
echo.
pause

