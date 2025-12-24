@echo off
echo ========================================
echo Comprehensive Test and Debug Suite
echo ========================================
echo.

REM Check if server is running
curl -s http://localhost:8101 >nul 2>&1
if errorlevel 1 (
    echo ERROR: Server is not running on http://localhost:8101
    echo Please start the server first:
    echo   uvicorn app.main:app --reload --port 8101
    pause
    exit /b 1
)

echo Running comprehensive tests...
echo This will test:
echo   - Backend API endpoints
echo   - Frontend pages
echo   - DataTable integration
echo   - Console error checks
echo.

python scripts/comprehensive_test_debug.py

if errorlevel 1 (
    echo.
    echo Some tests failed. Please check the output above.
    echo Report saved to: test_report.json
    pause
    exit /b 1
)

echo.
echo All tests completed!
echo Report saved to: test_report.json
pause

