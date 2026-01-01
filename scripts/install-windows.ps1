# KeyLab Bridge - Windows Installation Script (PowerShell)
# =========================================================
# Run with: powershell -ExecutionPolicy Bypass -File install-windows.ps1

Write-Host ""
Write-Host "  KeyLab Bridge - Windows Installation" -ForegroundColor Cyan
Write-Host "  =====================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Python not found. Please install Python 3.11+" -ForegroundColor Red
    Write-Host "Download from: https://www.python.org/downloads/windows/"
    Read-Host "Press Enter to exit"
    exit 1
}

# Check Python version
$versionMatch = $pythonVersion -match "Python (\d+)\.(\d+)"
if ($Matches) {
    $major = [int]$Matches[1]
    $minor = [int]$Matches[2]
    if ($major -lt 3 -or ($major -eq 3 -and $minor -lt 11)) {
        Write-Host "WARNING: Python 3.11+ recommended. Found: $pythonVersion" -ForegroundColor Yellow
    }
}

# Get script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectDir = Split-Path -Parent $scriptDir

Write-Host "Project directory: $projectDir"
Set-Location $projectDir

# Create virtual environment
Write-Host ""
Write-Host "Creating virtual environment..." -ForegroundColor Cyan
if (Test-Path "venv") {
    Write-Host "Virtual environment already exists"
} else {
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to create virtual environment" -ForegroundColor Red
        Read-Host "Press Enter to exit"
        exit 1
    }
}

# Activate virtual environment
Write-Host "Activating virtual environment..."
& ".\venv\Scripts\Activate.ps1"

# Upgrade pip
Write-Host ""
Write-Host "Upgrading pip..." -ForegroundColor Cyan
python -m pip install --upgrade pip

# Install package
Write-Host ""
Write-Host "Installing KeyLab Bridge..." -ForegroundColor Cyan
pip install -e .
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Installation failed" -ForegroundColor Red
    Write-Host ""
    Write-Host "If python-rtmidi fails to install, you need Visual Studio Build Tools:"
    Write-Host "https://visualstudio.microsoft.com/visual-cpp-build-tools/"
    Write-Host ""
    Write-Host "Or try: pip install python-rtmidi --only-binary :all:"
    Read-Host "Press Enter to exit"
    exit 1
}

# Create config directory
$configDir = "$env:APPDATA\keylab-bridge"
if (!(Test-Path $configDir)) {
    Write-Host ""
    Write-Host "Creating config directory: $configDir" -ForegroundColor Cyan
    New-Item -ItemType Directory -Path $configDir -Force | Out-Null
    Copy-Item "config\default.yaml" "$configDir\config.yaml"
}

# Test installation
Write-Host ""
Write-Host "Testing installation..." -ForegroundColor Cyan
keylab-bridge --version

Write-Host ""
Write-Host "Installation complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "  1. Connect your KeyLab mk3"
Write-Host "  2. Run: keylab-bridge scan"
Write-Host "  3. Run: keylab-bridge start"
Write-Host ""
Write-Host "Configuration file: $configDir\config.yaml"
Write-Host ""

Read-Host "Press Enter to exit"
