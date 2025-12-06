@echo off
echo ====================================
echo Starting EmotionSpeak Backend Server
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
echo Checking Python...
venv\Scripts\python.exe --version

echo.
echo Checking imports...
venv\Scripts\python.exe -c "import fastapi, uvicorn; print('Dependencies OK')" || (
    echo ERROR: Dependencies not installed!
    echo Please run: pip install -r requirements.txt
    pause
    exit /b 1
)

echo.
echo Starting FastAPI server on http://localhost:8001
echo Press Ctrl+C to stop
echo.

venv\Scripts\python.exe app.py

pause

