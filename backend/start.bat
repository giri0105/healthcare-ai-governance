@echo off
REM Quick Start Script for Healthcare AI Governance Backend (Windows)

echo ================================
echo Healthcare AI Governance Backend
echo ================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate

echo.
echo Installing/updating dependencies...
pip install -r requirements.txt

echo.
echo Checking environment file...
if not exist ".env" (
    echo Creating .env from template...
    copy .env.example .env
    echo IMPORTANT: Edit .env file with your API keys before running!
    echo.
    pause
)

echo.
echo Starting FastAPI server...
echo API will be available at: http://localhost:8000
echo API Documentation: http://localhost:8000/api/docs
echo.

uvicorn main:app --reload --host 0.0.0.0 --port 8000
