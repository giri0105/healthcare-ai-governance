@echo off
REM Healthcare AI Governance Platform - Setup Script for Windows
REM This script helps automate the initial setup process

echo ============================================================
echo Healthcare AI Governance Platform - Setup Wizard
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.10+ from https://python.org
    pause
    exit /b 1
)

echo [OK] Python found: 
python --version
echo.

REM Check if we're in the correct directory
if not exist "backend\requirements.txt" (
    echo [ERROR] Please run this script from the project root directory
    pause
    exit /b 1
)

echo [INFO] Installing backend dependencies...
echo.
cd backend
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo.
echo [OK] Dependencies installed successfully
echo.

REM Check if .env file exists and has database password
echo [INFO] Checking environment configuration...
echo.

findstr /C:"YOUR-PASSWORD" .env >nul 2>&1
if %errorlevel% equ 0 (
    echo.
    echo ============================================================
    echo [ACTION REQUIRED] Database Password Not Configured
    echo ============================================================
    echo.
    echo Please follow these steps:
    echo 1. Go to: https://supabase.com/dashboard/project/cyrwrppngkbzgjruarpr/settings/database
    echo 2. Find "Connection string" section
    echo 3. Copy your database password
    echo 4. Edit backend\.env file
    echo 5. Replace [YOUR-PASSWORD] with your actual password
    echo.
    echo Then run this script again.
    echo.
    pause
    exit /b 1
)

echo [OK] Environment configuration looks good
echo.

echo ============================================================
echo Next Steps:
echo ============================================================
echo.
echo 1. Run Database Migration
echo    - Go to: https://supabase.com/dashboard/project/cyrwrppngkbzgjruarpr/sql
echo    - Open backend\supabase_migration.sql
echo    - Copy all content and paste into SQL Editor
echo    - Click "Run" to create tables
echo.
echo 2. Verify Setup
echo    - Run: python verify_setup.py
echo.
echo 3. Start Backend Server
echo    - Run: start.bat (or: uvicorn app.main:app --reload)
echo.
echo ============================================================
echo.

set /p CONTINUE="Would you like to run the verification script now? (y/n): "
if /i "%CONTINUE%"=="y" (
    echo.
    echo Running verification script...
    echo.
    python verify_setup.py
    echo.
)

echo.
echo ============================================================
echo Setup complete! Read DATABASE_README.md for full details.
echo ============================================================
echo.
pause
