# Installation Guide

This guide covers the complete installation process for KeyLab Bridge on macOS.

## Prerequisites

### Software Requirements

- **Python 3.11+**: Download from [python.org](https://www.python.org/downloads/) or install via Homebrew
- **Arturia MIDI Control Center**: Download from [Arturia](https://www.arturia.com/support/downloads&manuals)
- **PreSonus Studio One**: Any version with MCU (Mackie Control) support

### Hardware Requirements

- Arturia KeyLab mk3 (49, 61, or 88 keys)
- USB connection to your Mac

## Step 1: Install Python

If you don't have Python 3.11+ installed:

```bash
# Using Homebrew (recommended)
brew install python@3.11

# Verify installation
python3 --version  # Should show 3.11.x or higher
```

## Step 2: Install KeyLab Bridge

### Option A: Install from Source (Recommended for Development)

```bash
# Clone the repository
git clone https://github.com/simonkansara/keylab-bridge.git
cd keylab-bridge

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate

# Install the package
pip install -e .
```

### Option B: Install from PyPI (Once Published)

```bash
pip install keylab-bridge
```

## Step 3: Configure KeyLab mk3

### In MIDI Control Center

1. Connect your KeyLab mk3 via USB
2. Open **Arturia MIDI Control Center**
3. Select your KeyLab mk3 from the device list
4. Go to **Device Settings** tab
5. Under **DAW**, set:
   - **Protocol**: Mackie (or "Both" if you want HUI compatibility)
   - **DAW Port**: Enabled
6. Click **Store** to save settings

### Verify DAW Mode

1. On your KeyLab mk3, press the **Settings** button (above Prog)
2. Navigate to **Global** → **DAW Protocol**
3. Ensure it shows your selected protocol

## Step 4: Configure Studio One

1. Open **Studio One**
2. Go to **Studio One** → **Preferences** (Cmd+,)
3. Click **External Devices**
4. Click **Add...**
5. Select **Mackie** → **Control**
6. Configure:
   - **Receive From**: KeyLab mk3 DAW (or KeyLab 49/61/88 mk3 DAW)
   - **Send To**: KeyLab mk3 DAW
7. Click **OK**

### Verify Connection

1. In Studio One, check that the Mackie Control shows as "Active" in External Devices
2. Press Play on your KeyLab - it should control Studio One transport

## Step 5: Start KeyLab Bridge

```bash
# Activate virtual environment (if used)
source venv/bin/activate

# Verify KeyLab is detected
keylab-bridge scan

# Expected output:
# KeyLab mk3 found!
#   DAW Port:  KeyLab mk3 DAW
#   MIDI Port: KeyLab mk3 MIDI

# Start the bridge
keylab-bridge start
```

## Step 6: Test the Installation

### Test LCD Display

```bash
keylab-bridge test-lcd -m "Hello Studio One!"
```

You should see the message appear on your KeyLab's LCD screen.

### Test LEDs

```bash
keylab-bridge test-leds
```

The transport buttons and pads should light up with various colors.

## Configuration (Optional)

Create a custom configuration file:

```bash
# Create config directory
mkdir -p ~/.keylab-bridge

# Copy default config
cp config/default.yaml ~/.keylab-bridge/config.yaml

# Edit to customize
nano ~/.keylab-bridge/config.yaml
```

Start with custom config:

```bash
keylab-bridge start -c ~/.keylab-bridge/config.yaml
```

## Auto-Start on Login (Optional)

### Using launchd (Recommended)

1. Create a plist file:

```bash
cat > ~/Library/LaunchAgents/com.keylab-bridge.plist << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.keylab-bridge</string>
    <key>ProgramArguments</key>
    <array>
        <string>/path/to/your/venv/bin/keylab-bridge</string>
        <string>start</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/tmp/keylab-bridge.log</string>
    <key>StandardErrorPath</key>
    <string>/tmp/keylab-bridge.err</string>
</dict>
</plist>
EOF
```

2. Load the service:

```bash
launchctl load ~/Library/LaunchAgents/com.keylab-bridge.plist
```

## Troubleshooting

If you encounter issues, see [troubleshooting.md](troubleshooting.md).

### Common Issues

**"KeyLab mk3 not found"**
- Ensure KeyLab is connected via USB
- Check DAW mode is enabled in MIDI Control Center
- Try disconnecting and reconnecting the USB cable

**"Failed to connect to KeyLab"**
- Close any other applications using the KeyLab MIDI ports
- Restart MIDI services: `sudo killall -9 coreaudiod`

**"No response from Studio One"**
- Verify Mackie Control is properly configured in Studio One
- Check both Receive From and Send To are set to the DAW port
