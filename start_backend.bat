@echo off
echo ====================================
echo EmotionSpeak Backend Startup
echo ====================================
echo.

cd /d "%~dp0backend"

if not exist "venv" (
    echo ERROR: Virtual environment not found!
    echo Please run setup.bat first.
    pause
    exit /b 1
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Starting FastAPI server...
echo Server will run at http://localhost:8000
echo Press Ctrl+C to stop
echo.

python app.py

pause
