@echo off
:: KeyLab Bridge - Windows Startup Script
:: =======================================

title KeyLab Bridge

echo.
echo  KeyLab Bridge - Arturia KeyLab mk3 for Studio One
echo  ==================================================
echo.

:: Check if running from virtual environment
if exist "%~dp0..\venv\Scripts\python.exe" (
    echo Using virtual environment...
    call "%~dp0..\venv\Scripts\activate.bat"
) else if exist "%~dp0..\venv\Scripts\activate.bat" (
    echo Using virtual environment...
    call "%~dp0..\venv\Scripts\activate.bat"
)

:: Check if keylab-bridge is available
where keylab-bridge >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo ERROR: keylab-bridge not found in PATH
    echo Please install with: pip install -e .
    pause
    exit /b 1
)

:: Scan for KeyLab first
echo Scanning for KeyLab mk3...
keylab-bridge scan
echo.

:: Start the bridge
echo Starting KeyLab Bridge...
echo Press Ctrl+C to stop
echo.

keylab-bridge start

:: If we get here, the bridge exited
echo.
echo KeyLab Bridge stopped.
pause
