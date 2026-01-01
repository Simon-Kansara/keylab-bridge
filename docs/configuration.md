# Configuration Reference

KeyLab Bridge uses YAML configuration files. This document describes all available options.

## Configuration File Location

KeyLab Bridge looks for configuration in these locations (in order):

1. Path specified via `-c` / `--config` command line option
2. `~/.keylab-bridge/config.yaml`
3. Built-in defaults

## Full Configuration Reference

```yaml
# MIDI Port Configuration
midi:
  # Port name for KeyLab mk3 DAW mode
  # Usually auto-detected, but can be specified manually
  # Examples: "KeyLab mk3 DAW", "KeyLab 49 mk3 DAW"
  keylab_daw_port: "KeyLab mk3 DAW"

  # Port name for KeyLab mk3 MIDI port
  # Used for additional MIDI data if needed
  keylab_midi_port: "KeyLab mk3 MIDI"

  # Port for MCU communication (usually same as DAW port)
  mcu_port: "KeyLab mk3 DAW"

  # Auto-detect KeyLab ports (recommended)
  # When true, the above port names are used as fallbacks
  auto_detect: true

# Display Configuration
display:
  # Show track names on LCD when available from DAW
  show_track_names: true

  # Show VU meters on LCD (experimental)
  show_vu_meters: true

  # Default LCD brightness (0-127)
  default_brightness: 127

  # Seconds of inactivity before LCD dims (0 = never)
  idle_timeout_seconds: 300

# LED Color Configuration
# All colors are [R, G, B] arrays with values 0-127
leds:
  # Transport button colors
  play_color: [0, 127, 0]       # Color when playing
  stop_color: [127, 0, 0]       # Color when stopped
  record_color: [127, 0, 0]     # Color when recording

  # Channel strip colors
  mute_color: [127, 80, 0]      # Muted channel indicator
  solo_color: [127, 127, 0]     # Soloed channel indicator
  arm_color: [127, 0, 0]        # Record-armed channel

  # Default color for inactive buttons
  default_color: [40, 40, 40]

# Debug Settings
debug: false
log_level: "INFO"  # DEBUG, INFO, WARNING, ERROR
```

## MIDI Port Configuration

### Auto-Detection

With `auto_detect: true` (default), KeyLab Bridge automatically finds your KeyLab mk3 by scanning for ports containing:

- "KeyLab mk3 DAW"
- "KeyLab 49 mk3 DAW"
- "KeyLab 61 mk3 DAW"
- "KeyLab 88 mk3 DAW"

### Manual Configuration

If auto-detection fails, run `keylab-bridge scan` to see available ports, then specify them manually:

```yaml
midi:
  auto_detect: false
  keylab_daw_port: "KeyLab 61 mk3 DAW"
  keylab_midi_port: "KeyLab 61 mk3 MIDI"
  mcu_port: "KeyLab 61 mk3 DAW"
```

## Display Configuration

### Track Names

When `show_track_names` is enabled, the LCD displays the current track name received from Studio One via MCU protocol.

### VU Meters

`show_vu_meters` is experimental and may affect performance. It displays channel levels on the LCD.

### Brightness

`default_brightness` controls the initial LCD brightness (0 = off, 127 = maximum).

### Idle Timeout

`idle_timeout_seconds` specifies how long before the LCD dims after no activity. Set to 0 to disable dimming.

## LED Colors

Colors are specified as RGB arrays with values from 0-127 (not 0-255).

### Converting from Hex Colors

To convert a hex color like `#FF8000` to the 0-127 range:

```python
# #FF8000 → RGB (255, 128, 0) → 0-127 scale
r = 255 // 2  # = 127
g = 128 // 2  # = 64
b = 0 // 2    # = 0
# Result: [127, 64, 0]
```

### Predefined Color Examples

```yaml
leds:
  # Pure colors
  red: [127, 0, 0]
  green: [0, 127, 0]
  blue: [0, 0, 127]

  # Mixed colors
  yellow: [127, 127, 0]
  cyan: [0, 127, 127]
  magenta: [127, 0, 127]
  orange: [127, 64, 0]
  purple: [64, 0, 127]
  pink: [127, 32, 64]

  # Neutral
  white: [127, 127, 127]
  dim_white: [40, 40, 40]
  off: [0, 0, 0]
```

## Debug Settings

### Debug Mode

Enable `debug: true` for verbose output, useful when troubleshooting:

```yaml
debug: true
log_level: "DEBUG"
```

### Log Levels

- `DEBUG`: All messages including MIDI data
- `INFO`: Normal operation messages
- `WARNING`: Potential issues
- `ERROR`: Errors only

## Example Configurations

### Minimal (Transport Only)

```yaml
midi:
  auto_detect: true
display:
  show_track_names: false
  show_vu_meters: false
leds:
  default_color: [20, 20, 20]
log_level: "WARNING"
```

### Maximum Visibility (Live Performance)

```yaml
display:
  default_brightness: 127
  idle_timeout_seconds: 0
leds:
  play_color: [0, 127, 0]
  stop_color: [127, 127, 127]
  record_color: [127, 0, 0]
  default_color: [50, 50, 50]
```

### Low-Light Studio

```yaml
display:
  default_brightness: 60
  idle_timeout_seconds: 120
leds:
  play_color: [0, 80, 0]
  stop_color: [80, 80, 80]
  record_color: [80, 0, 0]
  default_color: [15, 15, 15]
```

## Applying Configuration Changes

Configuration is loaded at startup. To apply changes:

1. Save your configuration file
2. Stop KeyLab Bridge (Ctrl+C)
3. Restart: `keylab-bridge start`

No hot-reload is currently supported.
