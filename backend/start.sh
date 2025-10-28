#!/bin/bash

# Instacart MBA AI Chatbot - Startup Script

echo "======================================"
echo "Instacart MBA AI Chatbot API"
echo "======================================"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    echo "Please update .env with your configuration"
    echo ""
fi

# Install/update dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Check environment variables
if [ -z "$DATABASE_URL" ] && [ -z "$OPENAI_API_KEY" ]; then
    echo "Warning: Environment variables not set in .env"
    echo "Please ensure DATABASE_URL and OPENAI_API_KEY are configured"
    echo ""
fi

# Start the server
echo "Starting FastAPI server..."
echo "Server will be available at http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

