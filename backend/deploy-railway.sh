#!/bin/bash
# Quick Deploy Script for Railway (Linux/Mac)
# This script helps you deploy MediGuard AI Backend to Railway.app

echo "========================================"
echo "MediGuard AI - Railway Deployment"
echo "========================================"
echo ""

# Check if Railway CLI is installed
if ! command -v railway &> /dev/null; then
    echo "Railway CLI not found. Installing..."
    npm install -g @railway/cli
    if [ $? -ne 0 ]; then
        echo "Failed to install Railway CLI. Please install Node.js first."
        exit 1
    fi
fi

echo "Railway CLI is installed."
echo ""

# Login to Railway
echo "Please login to Railway..."
railway login

if [ $? -ne 0 ]; then
    echo "Failed to login to Railway. Please try again."
    exit 1
fi

echo ""
echo "Creating new Railway project..."
railway init

if [ $? -ne 0 ]; then
    echo "Failed to create Railway project."
    exit 1
fi

echo ""
echo "Adding PostgreSQL database..."
railway add --plugin postgresql

echo ""
echo "Setting environment variables..."
echo "Please enter your Google Gemini API Key:"
read -p "Gemini API Key: " GEMINI_KEY

railway variables set ENVIRONMENT=production
railway variables set APP_NAME="MediGuard AI Healthcare Governance Platform"
railway variables set APP_VERSION=2.0.0
railway variables set LOG_LEVEL=INFO
railway variables set ALLOWED_ORIGINS=*
railway variables set GEMINI_API_KEY=$GEMINI_KEY

echo ""
echo "Deploying to Railway..."
railway up

if [ $? -eq 0 ]; then
    echo ""
    echo "========================================"
    echo "Deployment Successful!"
    echo "========================================"
    echo ""
    echo "Your backend is now live!"
    echo ""
    echo "To get your URL, run: railway domain"
    echo "To view logs, run: railway logs"
    echo "To open dashboard, run: railway open"
    echo ""
    railway domain
else
    echo "Deployment failed. Please check the errors above."
fi

echo ""
