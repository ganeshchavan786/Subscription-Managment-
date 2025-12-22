@echo off
REM Quick launcher for auto-start setup
REM This will open CMD as admin and run setup

echo ========================================
echo Auto-Start Setup Launcher
echo ========================================
echo.
echo This will open Command Prompt as Administrator
echo and run the setup script.
echo.
echo Press any key to continue...
pause >nul

REM Get tools directory
set TOOLS_DIR=%~dp0

REM Open CMD as admin and run setup
powershell -Command "Start-Process cmd -ArgumentList '/c cd /d \"%TOOLS_DIR%\" && setup_autostart.bat && pause' -Verb RunAs"

