@echo off
chcp 65001 >nul
set PYTHONUTF8=1

echo Snapchat Automation Launcher
echo ===========================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ and try again
    pause
    exit /b 1
)

REM Check if requirements are installed
echo Checking dependencies...
pip show selenium >nul 2>&1
if errorlevel 1 (
    echo Installing required dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)

echo.
echo Starting Snapchat Automation...
echo.
echo IMPORTANT: You will need to manually log in to Snapchat
echo The script will wait for you to complete the login process
echo.
echo Press any key to continue...
pause >nul

REM Run the automation script
python snapchat_automation.py

echo.
echo Automation completed. Press any key to exit...
pause >nul
