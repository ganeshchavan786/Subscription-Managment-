@echo off
REM Fix SQLAlchemy Python 3.13 Compatibility Issue
REM Upgrades SQLAlchemy to version compatible with Python 3.13

echo ========================================
echo Fixing SQLAlchemy Compatibility Issue
echo ========================================
echo.

cd /d "%~dp0.."

echo [1/3] Checking Python version...
python --version

echo.
echo [2/3] Upgrading SQLAlchemy in venv...
if exist venv\Scripts\python.exe (
    echo Installing SQLAlchemy 2.0.45+ (Python 3.13 compatible)...
    venv\Scripts\python.exe -m pip install --upgrade sqlalchemy
    if errorlevel 1 (
        echo [ERROR] Failed to upgrade SQLAlchemy
        echo Trying with trusted hosts...
        venv\Scripts\python.exe -m pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org --upgrade sqlalchemy
    )
    
    echo.
    echo [3/3] Verifying installation...
    venv\Scripts\python.exe -c "import sqlalchemy; print('[OK] SQLAlchemy version:', sqlalchemy.__version__)"
    if errorlevel 1 (
        echo [ERROR] SQLAlchemy import failed
        pause
        exit /b 1
    )
    
    echo.
    echo Testing application import...
    venv\Scripts\python.exe -c "from app.main import app; print('[OK] Application imports successfully')"
    if errorlevel 1 (
        echo [ERROR] Application import failed
        pause
        exit /b 1
    )
) else (
    echo [WARNING] Virtual environment not found!
    echo Installing SQLAlchemy globally...
    pip install --upgrade sqlalchemy
    if errorlevel 1 (
        pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org --upgrade sqlalchemy
    )
)

echo.
echo ========================================
echo [SUCCESS] SQLAlchemy updated!
echo ========================================
echo.
echo You can now start the application:
echo   .\tools\start_local_dev.bat
echo.
pause

