@echo off
echo ====================================
echo EmotionSpeak Setup Script
echo ====================================
echo.

cd /d "%~dp0"

echo [1/5] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    pause
    exit /b 1
)
python --version
echo.

echo [2/5] Creating virtual environment...
cd backend
if exist "venv" (
    echo Virtual environment already exists, skipping...
) else (
    python -m venv venv
    echo Virtual environment created!
)
echo.

echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat
echo.

echo [4/5] Installing dependencies...
pip install -r requirements.txt
echo.

echo [5/5] Training ML model...
python train_model.py
echo.

echo ====================================
echo Setup Complete!
echo ====================================
echo.
echo Next steps:
echo 1. Create .env file with your OpenAI API key (optional)
echo 2. Run start_backend.bat to start the server
echo 3. Load Chrome extension from chrome-extension folder
echo.
echo See SETUP_GUIDE.md for detailed instructions.
echo.
pause
