@echo off
REM Setup script for Notion to ShopRite Integration (Windows)

echo =========================================
echo Notion to ShopRite Integration Setup
echo =========================================
echo.

REM Check Python
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo X Python not found. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

python --version
echo.

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

echo Virtual environment created
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip >nul 2>&1

REM Install dependencies
echo Installing Python dependencies...
pip install -r requirements.txt

echo Dependencies installed
echo.

REM Install Playwright browsers
echo Installing Playwright browsers...
playwright install chromium

echo Playwright browsers installed
echo.

REM Create .env file if it doesn't exist
if not exist .env (
    echo Creating .env file from template...
    copy .env.example .env
    echo .env file created
    echo.
    echo WARNING: Edit the .env file and add your credentials:
    echo    - NOTION_API_TOKEN
    echo    - NOTION_DATABASE_ID
    echo    - SHOPRITE_EMAIL
    echo    - SHOPRITE_PASSWORD
) else (
    echo .env file already exists, skipping...
)

REM Create logs directory
if not exist logs mkdir logs

echo.
echo =========================================
echo Setup Complete!
echo =========================================
echo.
echo Next steps:
echo 1. Edit the .env file with your credentials:
echo    notepad .env
echo.
echo 2. Activate the virtual environment:
echo    venv\Scripts\activate.bat
echo.
echo 3. Run the application:
echo    python main.py
echo.
echo For detailed setup instructions, see README.md
echo.

pause
