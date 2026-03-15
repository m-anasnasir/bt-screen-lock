@echo off
setlocal
echo =============================================
echo   BT Proximity Lock - Setup ^& Launch
echo =============================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Install Python 3.9+ from https://python.org
    pause
    exit /b 1
)

:: Install dependencies
echo [1/2] Installing dependencies...
python -m pip install --upgrade pip --quiet
python -m pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [ERROR] Dependency install failed. Check your internet connection and requirements.txt.
    pause
    exit /b 1
)

echo [2/2] Launching BT Proximity Lock...
echo.
python bt_lock.py
pause