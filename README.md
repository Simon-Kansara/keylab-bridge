# KeyLab Bridge

**Middleware for Arturia KeyLab mk3 integration with PreSonus Studio One**

KeyLab Bridge provides full integration between your Arturia KeyLab mk3 MIDI controller and PreSonus Studio One DAW, including:

- Full LCD display control (track names, parameters, modes)
- RGB LED feedback for transport, mixer, and pad states
- Bidirectional MCU communication with Studio One
- Multiple operation modes (Mixer, Transport, Plugin)
- Customizable configuration via YAML

## Quick Start

### Prerequisites

- Python 3.11 or higher
- Arturia KeyLab mk3 (49, 61, or 88 keys)
- PreSonus Studio One (any version with MCU support)
- Arturia MIDI Control Center (for configuring DAW mode)

### Installation

#### macOS

```bash
# Clone the repository
git clone https://github.com/simonkansara/keylab-bridge.git
cd keylab-bridge

# Install with pip
pip install -e .
```

#### Windows

```powershell
# Clone the repository
git clone https://github.com/simonkansara/keylab-bridge.git
cd keylab-bridge

# Run the installation script
powershell -ExecutionPolicy Bypass -File scripts\install-windows.ps1
```

Or manually:

```cmd
python -m venv venv
venv\Scripts\activate
pip install -e .
```

See [docs/installation-windows.md](docs/installation-windows.md) for detailed Windows instructions.

### First Run

1. **Configure KeyLab mk3 in MIDI Control Center:**
   - Open Arturia MIDI Control Center
   - Select your KeyLab mk3
   - Go to Device Settings → DAW
   - Set DAW Mode to "Mackie" or "Both"

2. **Configure Studio One:**
   - Go to Studio One → Preferences → External Devices
   - Click "Add..." → Choose "Mackie Control"
   - Set Receive From: "KeyLab mk3 DAW"
   - Set Send To: "KeyLab mk3 DAW"

3. **Start KeyLab Bridge:**

```bash
# Scan for MIDI ports
keylab-bridge scan

# Start the bridge
keylab-bridge start
```

## Usage

### Commands

```bash
# Start the bridge
keylab-bridge start

# Start with custom config
keylab-bridge start -c /path/to/config.yaml

# Start with debug logging
keylab-bridge start -d

# Scan MIDI ports
keylab-bridge scan

# Test LCD display
keylab-bridge test-lcd -m "Hello World"

# Test LED control
keylab-bridge test-leds
```

### Operation Modes

KeyLab Bridge supports three operation modes, switchable via Context Button 4:

#### Mixer Mode (Default)
- **Faders**: Control track volumes
- **Encoders**: Control pan
- **Pads 1-8**: Toggle mute for channels 1-8
- **Pads 9-16**: Toggle solo for channels 1-8
- **Context 1/2**: Bank left/right

#### Transport Mode
- **Jog Wheel**: Timeline navigation
- **Pad 1**: Return to start
- **Pad 2**: Toggle loop
- **Context 1/2**: Previous/next marker

#### Plugin Mode
- **Encoders**: Control plugin parameters
- **Pad 1/2**: Previous/next preset
- **Context 1/2**: Previous/next parameter page

## Configuration

Copy the default configuration to customize:

**macOS/Linux:**
```bash
mkdir -p ~/.keylab-bridge
cp config/default.yaml ~/.keylab-bridge/config.yaml
```

**Windows:**
```cmd
mkdir %APPDATA%\keylab-bridge
copy config\default.yaml %APPDATA%\keylab-bridge\config.yaml
```

See [docs/configuration.md](docs/configuration.md) for full configuration reference.

### Example Configurations

- `config/examples/minimal.yaml` - Basic transport only
- `config/examples/mixer-focus.yaml` - Optimized for mixing
- `config/examples/producer.yaml` - Balanced for production
- `config/examples/live-performance.yaml` - High visibility for stage

## Documentation

- [Installation Guide (macOS)](docs/installation.md)
- [Installation Guide (Windows)](docs/installation-windows.md)
- [Configuration Reference](docs/configuration.md)
- [Usage Guide](docs/usage.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Customization](docs/customization.md)

## Technical Details

KeyLab Bridge uses:

- **SysEx** for KeyLab LCD and LED control
- **MCU (Mackie Control Universal)** protocol for DAW communication
- **mido** library for MIDI I/O

### SysEx Reference

Based on reverse-engineered documentation from the KeyLab Essential mk3:

- Manufacturer ID: `00 20 6B` (Arturia)
- DAW Mode activation: `F0 00 20 6B 7F 42 02 0F 40 5A 01 F7`
- LED control: `F0 00 20 6B 7F 42 04 01 16 [button] [R] [G] [B] F7`

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run linter
ruff check src/

# Type checking
mypy src/
```

## License

MIT License - see [LICENSE](LICENSE) for details.

## Acknowledgments

- [Arturia KeyLab Essential mk3 Programming Guide](https://github.com/PrzemekBarski/arturia-keylab-essential-mk3-programming-guide) - SysEx documentation
- [mido](https://mido.readthedocs.io/) - MIDI library for Python
