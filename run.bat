@echo off
echo ==========================================
echo DSA Daily Question Agent
echo ==========================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt
echo.

REM Initialize database if it doesn't exist
if not exist "data\dsa_agent.db" (
    echo Initializing database...
    python init_db.py
    echo.
)

REM Start the application
echo Starting DSA Daily Question Agent...
echo.
echo Server will be available at: http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo.
python main.py

pause
