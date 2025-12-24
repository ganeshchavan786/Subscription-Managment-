@echo off
echo ========================================
echo DataTable Implementation Test
echo ========================================
echo.

REM Check if server is running
curl -s http://localhost:8009 >nul 2>&1
if errorlevel 1 (
    echo ERROR: Server is not running on http://localhost:8009
    echo Please start the server first:
    echo   python -m uvicorn app.main:app --reload --port 8009
    pause
    exit /b 1
)

echo Running DataTable tests...
echo.

python scripts/test_datatable_implementation.py

if errorlevel 1 (
    echo.
    echo Some tests failed. Please check the output above.
    pause
    exit /b 1
)

echo.
echo All tests passed!
pause

