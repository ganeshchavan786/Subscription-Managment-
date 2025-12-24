@echo off
REM Push Docker image to GitHub Container Registry (GHCR)
REM Usage: scripts\push_to_ghcr.bat [tag]

setlocal enabledelayedexpansion

REM Configuration
set GITHUB_USERNAME=ganeshchavan786
set IMAGE_NAME=subscription-managment
set REGISTRY=ghcr.io
set TAG=%1
if "%TAG%"=="" set TAG=latest

REM Full image name
set FULL_IMAGE_NAME=%REGISTRY%/%GITHUB_USERNAME%/%IMAGE_NAME%:%TAG%

echo ==========================================
echo Pushing Docker Image to GHCR
echo ==========================================
echo Image: %FULL_IMAGE_NAME%
echo.

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not running
    pause
    exit /b 1
)

REM Login to GHCR (if not already logged in)
echo [INFO] Checking GHCR authentication...
echo Please login to GHCR if not already logged in:
echo   docker login %REGISTRY% -u %GITHUB_USERNAME%
echo.
echo You'll need a GitHub Personal Access Token (PAT) with 'write:packages' permission
pause

REM Build image
echo [BUILD] Building Docker image...
docker build -t %FULL_IMAGE_NAME% .

if errorlevel 1 (
    echo [ERROR] Build failed
    pause
    exit /b 1
)

REM Push image
echo [PUSH] Pushing image to GHCR...
docker push %FULL_IMAGE_NAME%

if errorlevel 1 (
    echo [ERROR] Push failed
    pause
    exit /b 1
)

echo.
echo [SUCCESS] Successfully pushed: %FULL_IMAGE_NAME%
echo.
echo To pull this image:
echo   docker pull %FULL_IMAGE_NAME%
echo.
echo View on GitHub:
echo   https://github.com/%GITHUB_USERNAME%?tab=packages
pause

