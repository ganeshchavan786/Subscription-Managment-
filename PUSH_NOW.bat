@echo off
echo ========================================
echo  GitHub Push Script
echo ========================================
echo.
echo Step 1: Create repository on GitHub first!
echo Go to: https://github.com/new
echo Repository name: subscription-saas
echo Visibility: Public
echo.
echo Step 2: After creating, enter your GitHub username:
set /p GITHUB_USER="GitHub Username: "

echo.
echo Adding remote repository...
git remote add origin https://github.com/%GITHUB_USER%/subscription-saas.git

echo.
echo Renaming branch to main...
git branch -M main

echo.
echo Pushing to GitHub...
git push -u origin main

echo.
echo ========================================
echo  Done! Check your repository on GitHub
echo ========================================
pause

