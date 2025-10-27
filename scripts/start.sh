#!/bin/bash

# Alexa Voice Assistant Startup Script

set -e

echo "🎤 Starting Alexa Voice Assistant..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Check for .env file
if [ ! -f ".env" ]; then
    echo "⚠️  No .env file found. Copying from .env.example..."
    cp .env.example .env
    echo "📝 Please edit .env file with your AWS credentials before running the application."
    exit 1
fi

# Create logs directory
mkdir -p logs

# Start the application
echo "🚀 Starting application..."
python main.py