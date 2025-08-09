@echo off
echo ========================================
echo Engineering Lesson Plan Generator
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

REM Check if requirements are installed
echo Checking dependencies...
python -c "import fitz, pytesseract, pdf2image, pandas, flask" >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Create directories if they don't exist
if not exist "uploads" mkdir uploads
if not exist "outputs" mkdir outputs
if not exist "templates" mkdir templates

echo.
echo Starting the application...
echo.
echo The web interface will be available at: http://localhost:5000
echo Press Ctrl+C to stop the application
echo.

REM Start the Flask application
python app.py

pause
