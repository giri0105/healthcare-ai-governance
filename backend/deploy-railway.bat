@echo off
REM Quick Deploy Script for Railway
REM This script helps you deploy MediGuard AI Backend to Railway.app

echo ========================================
echo MediGuard AI - Railway Deployment
echo ========================================
echo.

REM Check if Railway CLI is installed
where railway >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Railway CLI not found. Installing...
    npm install -g @railway/cli
    if %ERRORLEVEL% NEQ 0 (
        echo Failed to install Railway CLI. Please install Node.js first.
        pause
        exit /b 1
    )
)

echo Railway CLI is installed.
echo.

REM Login to Railway
echo Please login to Railway...
railway login

if %ERRORLEVEL% NEQ 0 (
    echo Failed to login to Railway. Please try again.
    pause
    exit /b 1
)

echo.
echo Creating new Railway project...
railway init

if %ERRORLEVEL% NEQ 0 (
    echo Failed to create Railway project.
    pause
    exit /b 1
)

echo.
echo Adding PostgreSQL database...
railway add --plugin postgresql

echo.
echo Setting environment variables...
echo Please enter your Google Gemini API Key:
set /p GEMINI_KEY="Gemini API Key: "

railway variables set ENVIRONMENT=production
railway variables set APP_NAME="MediGuard AI Healthcare Governance Platform"
railway variables set APP_VERSION=2.0.0
railway variables set LOG_LEVEL=INFO
railway variables set ALLOWED_ORIGINS=*
railway variables set GEMINI_API_KEY=%GEMINI_KEY%

echo.
echo Deploying to Railway...
railway up

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================
    echo Deployment Successful!
    echo ========================================
    echo.
    echo Your backend is now live!
    echo.
    echo To get your URL, run: railway domain
    echo To view logs, run: railway logs
    echo To open dashboard, run: railway open
    echo.
    railway domain
) else (
    echo Deployment failed. Please check the errors above.
)

echo.
pause
