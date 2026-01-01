# Customization Guide

This guide explains how to customize KeyLab Bridge beyond the basic configuration.

## Custom LED Colors

### Color Scheme Examples

#### Dark Theme (Low Light Studio)

```yaml
leds:
  play_color: [0, 60, 0]        # Dim green
  stop_color: [60, 60, 60]      # Dim white
  record_color: [60, 0, 0]      # Dim red
  mute_color: [60, 40, 0]       # Dim orange
  solo_color: [60, 60, 0]       # Dim yellow
  arm_color: [60, 0, 0]         # Dim red
  default_color: [10, 10, 10]   # Very dim
```

#### Colorful Theme

```yaml
leds:
  play_color: [0, 127, 64]      # Teal
  stop_color: [127, 64, 127]    # Pink
  record_color: [127, 0, 64]    # Magenta
  mute_color: [127, 100, 0]     # Amber
  solo_color: [64, 127, 0]      # Lime
  arm_color: [127, 32, 0]       # Deep orange
  default_color: [32, 32, 64]   # Blue-ish
```

#### High Contrast (Accessibility)

```yaml
leds:
  play_color: [0, 127, 0]       # Pure green
  stop_color: [127, 127, 127]   # Pure white
  record_color: [127, 0, 0]     # Pure red
  mute_color: [127, 127, 0]     # Pure yellow
  solo_color: [0, 127, 127]     # Pure cyan
  arm_color: [127, 0, 127]      # Pure magenta
  default_color: [0, 0, 0]      # Off
```

## Custom Key Mappings

Currently, key mappings are defined in the source code. To customize:

### Modifying Mode Behavior

Edit the mode files in `src/keylab_bridge/modes/`:

- `mixer.py` - Mixer mode mappings
- `transport.py` - Transport mode mappings
- `plugin.py` - Plugin mode mappings

### Example: Changing Pad Functions

In `src/keylab_bridge/modes/mixer.py`, find the `handle_message` method:

```python
def handle_message(self, msg: mido.Message) -> bool:
    # ...
    if msg.type == "note_on" and msg.velocity > 0:
        # Pads 1-8: Toggle mute for channels 1-8
        if 0x24 <= msg.note <= 0x2B:
            channel = msg.note - 0x24
            self._mixer.toggle_mute(channel)
            return True
```

To change pads 1-8 from mute to record arm:

```python
        if 0x24 <= msg.note <= 0x2B:
            channel = msg.note - 0x24
            self._mixer.toggle_rec_arm(channel)  # Changed from toggle_mute
            return True
```

## Creating Custom Modes

### Adding a New Mode

1. Create a new file `src/keylab_bridge/modes/custom.py`:

```python
"""Custom mode for KeyLab mk3."""

from typing import TYPE_CHECKING
import mido
from loguru import logger

if TYPE_CHECKING:
    from keylab_bridge.handlers.transport import TransportHandler
    from keylab_bridge.display.lcd import LCDDisplay
    from keylab_bridge.display.leds import LEDController


class CustomMode:
    """Custom mode for specialized workflow."""

    NAME = "custom"

    def __init__(
        self,
        transport_handler: "TransportHandler",
        lcd: "LCDDisplay",
        leds: "LEDController",
    ) -> None:
        self._transport = transport_handler
        self._lcd = lcd
        self._leds = leds
        self._active = False

    def activate(self) -> None:
        self._active = True
        logger.info("Custom mode activated")
        self._lcd.show_two_lines(
            "Custom Mode",
            "Your workflow",
            header="KeyLab Bridge",
        )

    def deactivate(self) -> None:
        self._active = False

    def handle_message(self, msg: mido.Message) -> bool:
        if not self._active:
            return False

        # Handle transport (always available)
        if self._transport.handle_message(msg):
            return True

        # Add your custom handling here
        if msg.type == "note_on" and msg.velocity > 0:
            if msg.note == 0x24:  # Pad 1
                # Your custom action
                logger.info("Custom action triggered!")
                return True

        return False

    @property
    def is_active(self) -> bool:
        return self._active
```

2. Register the mode in `src/keylab_bridge/main.py`:

```python
from keylab_bridge.modes.custom import CustomMode

# In Bridge.__init__:
self._custom_mode: CustomMode | None = None

# In Bridge.start():
self._custom_mode = CustomMode(
    self._transport_handler, self._lcd, self._leds
)

# In Bridge._cycle_mode():
modes = ["mixer", "transport", "plugin", "custom"]  # Added custom
```

## Custom Display Layouts

### Adding Custom Screen Types

The LCD supports various screen types. To use them:

```python
from keylab_bridge.display.lcd import LCDDisplay, ScreenType, Icon

# Single line centered
lcd.show_single_line("Hello World", header="Title")

# Two lines with footer buttons
from keylab_bridge.display.lcd import FooterButton
lcd.show_two_lines(
    "Line 1",
    "Line 2",
    header="Header",
    footer_buttons=[
        FooterButton("Btn1"),
        FooterButton("Btn2"),
    ]
)

# With icon
lcd.show_with_icon(Icon.STUDIO_ONE, "Title", "Subtitle")

# Knob value display
lcd.show_knob_value("Filter", value=64, min_val=0, max_val=127)

# Fader value display
lcd.show_fader_value("Volume", value=100, max_val=127)

# Pan value display
lcd.show_pan_value("Track 1", value=64)  # 64 = center
```

## Integration Extensions

### Adding OSC Support

While not included by default, you could add OSC for extended control:

```python
# Requires: pip install python-osc

from pythonosc import udp_client

class OSCBridge:
    def __init__(self, host: str = "127.0.0.1", port: int = 9000):
        self.client = udp_client.SimpleUDPClient(host, port)

    def send_fader(self, channel: int, value: float):
        self.client.send_message(f"/track/{channel}/volume", value)

    def send_pan(self, channel: int, value: float):
        self.client.send_message(f"/track/{channel}/pan", value)
```

### Adding Keyboard Shortcuts

For functions not available via MCU:

```python
# Requires: pip install pynput

from pynput.keyboard import Controller, Key

keyboard = Controller()

def trigger_shortcut(key_combo):
    """Send keyboard shortcut to active application."""
    # Example: Cmd+Z for undo
    keyboard.press(Key.cmd)
    keyboard.press('z')
    keyboard.release('z')
    keyboard.release(Key.cmd)
```

## Development Setup

### Running from Source

```bash
# Clone and install in development mode
git clone https://github.com/simonkansara/keylab-bridge.git
cd keylab-bridge
pip install -e ".[dev]"

# Run tests
pytest

# Run linter
ruff check src/

# Type checking
mypy src/
```

### Debugging

Enable verbose logging:

```bash
keylab-bridge start -d
```

Or in code:

```python
from loguru import logger
logger.add("debug.log", level="DEBUG")
```

### MIDI Message Inspection

To see raw MIDI messages:

```python
def debug_callback(msg):
    print(f"MIDI: {msg}")

device.set_message_callback(debug_callback)
```

## Contributing

### Code Style

- Use `ruff` for formatting and linting
- Use type hints for all functions
- Document public methods with docstrings
- Write tests for new features

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

See [CONTRIBUTING.md](../CONTRIBUTING.md) for details.
