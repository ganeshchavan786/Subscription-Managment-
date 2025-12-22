@echo off
echo ========================================
echo Removing Auto-Start for Subscription SaaS
echo ========================================
echo.

echo Removing Task Scheduler entry...
schtasks /delete /tn "SubscriptionSaaS" /f >nul 2>&1
if %errorlevel% == 0 (
    echo [OK] Task Scheduler entry removed.
) else (
    echo [INFO] No Task Scheduler entry found.
)

echo.
echo Removing Startup Folder entry...
set STARTUP_FOLDER=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup
if exist "%STARTUP_FOLDER%\SubscriptionSaaS.bat" (
    del "%STARTUP_FOLDER%\SubscriptionSaaS.bat"
    echo [OK] Startup folder entry removed.
) else (
    echo [INFO] No Startup folder entry found.
)

echo.
echo ========================================
echo Auto-start removed!
echo ========================================
echo.
pause

