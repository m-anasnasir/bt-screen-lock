@echo off
setlocal
echo =============================================
echo   BT Proximity Lock - Device Scanner
echo =============================================
echo.
echo Make sure your phone Bluetooth is ON and set to DISCOVERABLE.
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
	echo [ERROR] Python not found. Install Python 3.9+ from https://python.org
	pause
	exit /b 1
)

:: Ensure scanner dependency exists
python -c "import bleak" >nul 2>&1
if errorlevel 1 (
	echo [INFO] Installing required packages...
	python -m pip install -r requirements.txt --quiet
	if errorlevel 1 (
		echo [ERROR] Dependency install failed. Check your internet connection.
		pause
		exit /b 1
	)
)

python scan_devices.py
pause