@echo off
echo ========================================
echo    PUSHING PROJECT TO GITHUB
echo ========================================
echo.

REM Check if Git is installed
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Git is not installed or not in PATH
    echo Please install Git first from: https://git-scm.com
    pause
    exit /b 1
)

echo ✓ Git is installed
echo.

REM Initialize Git repository
echo Initializing Git repository...
git init
if %errorlevel% neq 0 (
    echo ERROR: Failed to initialize Git repository
    pause
    exit /b 1
)

REM Add all files
echo Adding all files to Git...
git add .
if %errorlevel% neq 0 (
    echo ERROR: Failed to add files
    pause
    exit /b 1
)

REM Create first commit
echo Creating first commit...
git commit -m "Initial commit: Advanced Face Verification System with AI/ML features"
if %errorlevel% neq 0 (
    echo ERROR: Failed to create commit
    pause
    exit /b 1
)

REM Add remote origin
echo Setting up GitHub remote...
git remote add origin https://github.com/Pradeepsai7781/Advanced-Face-Verification-System.git
if %errorlevel% neq 0 (
    echo ERROR: Failed to add remote origin
    pause
    exit /b 1
)

REM Rename branch to main if needed
git branch -M main

echo.
echo ========================================
echo    READY TO PUSH TO GITHUB!
echo ========================================
echo.
echo Your project is ready to be pushed to GitHub.
echo.
echo When prompted, enter your GitHub credentials:
echo - Username: Your GitHub username
echo - Password: Your GitHub password OR Personal Access Token
echo.
echo NOTE: If you use 2FA, you'll need a Personal Access Token
echo       instead of your password.
echo.
echo Press any key to continue with push...
pause

REM Push to GitHub
echo Pushing to GitHub...
git push -u origin main

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo    SUCCESS! PROJECT PUSHED TO GITHUB
    echo ========================================
    echo.
    echo Your project is now available at:
    echo https://github.com/Pradeepsai7781/Advanced-Face-Verification-System
    echo.
    echo You can now:
    echo - View your code on GitHub
    echo - Share the repository link
    echo - Collaborate with others
    echo.
) else (
    echo.
    echo ========================================
    echo    PUSH FAILED
    echo ========================================
    echo.
    echo Possible reasons:
    echo - Invalid GitHub credentials
    echo - Repository doesn't exist
    echo - Network issues
    echo.
    echo Please check your credentials and try again.
)

echo Press any key to exit...
pause
