#!/bin/bash
# Quick Start Script for Healthcare AI Governance Backend (Unix/Linux/macOS)

echo "================================"
echo "Healthcare AI Governance Backend"
echo "================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo ""
echo "Installing/updating dependencies..."
pip install -r requirements.txt

echo ""
echo "Checking environment file..."
if [ ! -f ".env" ]; then
    echo "Creating .env from template..."
    cp .env.example .env
    echo "IMPORTANT: Edit .env file with your API keys before running!"
    echo ""
    read -p "Press enter to continue..."
fi

echo ""
echo "Starting FastAPI server..."
echo "API will be available at: http://localhost:8000"
echo "API Documentation: http://localhost:8000/api/docs"
echo ""

uvicorn main:app --reload --host 0.0.0.0 --port 8000
