@echo off
REM Alexa Voice Assistant Startup Script for Windows

echo 🎤 Starting Alexa Voice Assistant...

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Check for .env file
if not exist ".env" (
    echo ⚠️  No .env file found. Copying from .env.example...
    copy .env.example .env
    echo 📝 Please edit .env file with your AWS credentials before running the application.
    pause
    exit /b 1
)

REM Create logs directory
if not exist "logs" mkdir logs

REM Start the application
echo 🚀 Starting application...
python main.py

pause