# Installation Guide - Windows

This guide covers the installation of KeyLab Bridge on Windows.

## Prerequisites

### Software Requirements

- **Python 3.11+**: Download from [python.org](https://www.python.org/downloads/windows/)
- **Microsoft Visual C++ Build Tools**: Required for python-rtmidi compilation
- **Arturia MIDI Control Center**: Download from [Arturia](https://www.arturia.com/support/downloads&manuals)
- **PreSonus Studio One**: Any version with MCU support

### Hardware Requirements

- Arturia KeyLab mk3 (49, 61, or 88 keys)
- USB connection to your PC

## Step 1: Install Python

1. Download Python 3.11+ from [python.org](https://www.python.org/downloads/windows/)
2. Run the installer
3. **Important**: Check "Add Python to PATH" during installation
4. Verify installation:
   ```cmd
   python --version
   ```

## Step 2: Install Build Tools (Required for python-rtmidi)

The `python-rtmidi` library requires C++ compilation tools.

### Option A: Visual Studio Build Tools (Recommended)

1. Download [Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
2. Run the installer
3. Select "Desktop development with C++"
4. Install and restart your computer

### Option B: Pre-built Wheels

If you have issues with compilation, try installing from pre-built wheels:

```cmd
pip install python-rtmidi --only-binary :all:
```

## Step 3: Install KeyLab Bridge

### Option A: Install from Source

```cmd
:: Clone the repository
git clone https://github.com/simonkansara/keylab-bridge.git
cd keylab-bridge

:: Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate

:: Install the package
pip install -e .
```

### Option B: Install Standalone Executable

If a pre-built executable is available:

1. Download `keylab-bridge-windows.zip` from the Releases page
2. Extract to a folder (e.g., `C:\Program Files\KeyLab Bridge`)
3. Add the folder to your PATH or use the full path to run

## Step 4: Configure KeyLab mk3

### In MIDI Control Center

1. Connect your KeyLab mk3 via USB
2. Open **Arturia MIDI Control Center**
3. Select your KeyLab mk3
4. Go to **Device Settings** tab
5. Under **DAW**, set:
   - **Protocol**: Mackie (or "Both")
   - **DAW Port**: Enabled
6. Click **Store** to save

### Verify DAW Mode

On your KeyLab mk3:
1. Press the **Settings** button
2. Navigate to **Global** → **DAW Protocol**
3. Confirm it shows "Mackie" or your selected protocol

## Step 5: Configure Studio One

1. Open **Studio One**
2. Go to **Studio One** → **Options** (Ctrl+,)
3. Click **External Devices**
4. Click **Add...**
5. Select **Mackie** → **Control**
6. Configure:
   - **Receive From**: KeyLab mk3 DAW
   - **Send To**: KeyLab mk3 DAW
7. Click **OK**

## Step 6: Start KeyLab Bridge

### From Command Line

```cmd
:: Activate virtual environment (if used)
venv\Scripts\activate

:: Verify KeyLab is detected
keylab-bridge scan

:: Start the bridge
keylab-bridge start
```

### Using the Batch Script

Double-click `start-keylab-bridge.bat` in the installation folder.

## Step 7: Test the Installation

### Test LCD Display

```cmd
keylab-bridge test-lcd -m "Hello Windows!"
```

### Test LEDs

```cmd
keylab-bridge test-leds
```

## Configuration

Create a configuration file at:
```
%APPDATA%\keylab-bridge\config.yaml
```

Or specify a custom path:
```cmd
keylab-bridge start -c C:\path\to\config.yaml
```

## Auto-Start on Login

### Using Task Scheduler

1. Open **Task Scheduler** (search in Start menu)
2. Click **Create Basic Task**
3. Name: "KeyLab Bridge"
4. Trigger: "When I log on"
5. Action: "Start a program"
6. Program: `C:\path\to\venv\Scripts\keylab-bridge.exe`
7. Arguments: `start`
8. Finish

### Using Startup Folder

1. Press `Win+R`, type `shell:startup`, press Enter
2. Create a shortcut to `start-keylab-bridge.bat`
3. The bridge will start automatically on login

## Building Standalone Executable

To create a standalone `.exe` that doesn't require Python:

```cmd
:: Install build dependencies
pip install -e ".[build]"

:: Build executable
pyinstaller --onefile --name keylab-bridge src\keylab_bridge\main.py
```

The executable will be in `dist\keylab-bridge.exe`.

## Troubleshooting

### "python-rtmidi installation failed"

Install Visual Studio Build Tools (see Step 2) or try:
```cmd
pip install python-rtmidi --only-binary :all:
```

### "KeyLab mk3 not found"

1. Check USB connection
2. Open Device Manager → Sound, video and game controllers
3. Verify "KeyLab mk3" appears
4. Check MIDI Control Center shows the device

### "MIDI port access denied"

1. Close other applications using MIDI (DAWs, Analog Lab)
2. Restart the Windows Audio service:
   ```cmd
   net stop audiosrv && net start audiosrv
   ```

### Port Names on Windows

Windows MIDI port names may differ slightly:
- macOS: `KeyLab mk3 DAW`
- Windows: `KeyLab mk3` or `KeyLab 61 mk3`

Update your config.yaml if needed:
```yaml
midi:
  auto_detect: false
  keylab_daw_port: "KeyLab 61 mk3"
```

## Windows-Specific Notes

### MIDI Port Naming

Windows may show ports differently than macOS. Use `keylab-bridge scan` to see exact port names.

### Firewall

KeyLab Bridge doesn't require network access. If Windows Firewall prompts, you can safely deny network access.

### Antivirus

Some antivirus software may flag Python executables. Add an exception for:
- `keylab-bridge.exe`
- Your Python installation folder

### Performance

For best performance:
- Close unnecessary MIDI applications
- Disable unnecessary startup programs
- Use a USB 2.0 or 3.0 port (not a hub)
