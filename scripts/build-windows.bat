@echo off
:: KeyLab Bridge - Windows Build Script
:: =====================================
:: Creates a standalone executable using PyInstaller

title KeyLab Bridge - Build

echo.
echo  KeyLab Bridge - Windows Build
echo  ==============================
echo.

:: Check Python
python --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo ERROR: Python not found. Please install Python 3.11+
    pause
    exit /b 1
)

:: Activate virtual environment if exists
if exist "%~dp0..\venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call "%~dp0..\venv\Scripts\activate.bat"
)

:: Install build dependencies
echo Installing build dependencies...
pip install -e ".[build]"
if %ERRORLEVEL% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

:: Create spec file for PyInstaller
echo Creating PyInstaller spec...

:: Run PyInstaller
echo Building executable...
pyinstaller ^
    --onefile ^
    --name keylab-bridge ^
    --console ^
    --add-data "../config;config" ^
    --hidden-import=mido.backends.rtmidi ^
    --hidden-import=rtmidi ^
    ../src/keylab_bridge/main.py

if %ERRORLEVEL% neq 0 (
    echo ERROR: Build failed
    pause
    exit /b 1
)

echo.
echo Build complete!
echo Executable: dist\keylab-bridge.exe
echo.

:: Copy config files
echo Copying configuration files...
if not exist "dist\config" mkdir dist\config
copy /Y "..\config\default.yaml" "dist\config\"
xcopy /Y /E "..\config\examples" "dist\config\examples\" >nul

:: Copy startup script
copy /Y "start-keylab-bridge.bat" "dist\"

echo.
echo Distribution ready in: dist\
echo.
pause
