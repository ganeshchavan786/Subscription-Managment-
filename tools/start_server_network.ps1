# PowerShell script to start server on network
# Change to project root directory (parent of tools folder)
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location (Join-Path $scriptPath "..")

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Starting Subscription SaaS Server" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Stop any existing server on port 8008
Write-Host "Stopping any existing server on port 8008..." -ForegroundColor Yellow
$processes = Get-NetTCPConnection -LocalPort 8008 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
foreach ($pid in $processes) {
    if ($pid) {
        Write-Host "Killing process $pid" -ForegroundColor Yellow
        Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
    }
}

Start-Sleep -Seconds 2

Write-Host ""
Write-Host "Starting server on 0.0.0.0:8008 (Network Access)..." -ForegroundColor Green
Write-Host ""
Write-Host "Server will be accessible from:" -ForegroundColor Cyan
Write-Host "  - Local: http://127.0.0.1:8008" -ForegroundColor White
Write-Host "  - Network: http://192.168.0.149:8008" -ForegroundColor White
Write-Host ""
Write-Host "IMPORTANT: Look for 'Uvicorn running on http://0.0.0.0:8008'" -ForegroundColor Yellow
Write-Host ""

# Change to script directory
Set-Location $PSScriptRoot

# Start server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload

