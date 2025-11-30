@echo off
REM Job Scraper Demo Runner for Windows

echo =========================================
echo    JOB SCRAPER - DEMO SETUP
echo =========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo X Python is not installed
    exit /b 1
)

REM Check Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo X Node.js is not installed
    exit /b 1
)

echo + Python found
echo + Node.js found
echo.

REM Create virtual environment
if not exist "venv" (
    echo Creating Python virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate

REM Install dependencies
echo Installing Python dependencies...
pip install -q -r requirements.txt

echo Installing Node.js dependencies...
call npm install --silent

REM Copy .env
if not exist ".env" (
    echo Creating .env file...
    copy .env.example .env
)

REM Initialize database
echo Initializing database...
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('Database initialized')"

REM Run scrapers
echo Running Python scraper...
python scraper_python.py

echo Running Node.js scraper...
node scraper_nodejs.js

echo.
echo =========================================
echo    SETUP COMPLETE!
echo =========================================
echo.
echo Starting Flask server...
echo Dashboard: http://localhost:5000
echo API: http://localhost:5000/api
echo.
echo Press Ctrl+C to stop the server
echo.

REM Start Flask server
python app.py
