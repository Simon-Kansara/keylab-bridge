# Usage Guide

This guide explains how to use KeyLab Bridge with your KeyLab mk3 and Studio One.

## Starting the Bridge

### Basic Start

```bash
keylab-bridge start
```

### With Custom Configuration

```bash
keylab-bridge start -c ~/.keylab-bridge/config.yaml
```

### With Debug Output

```bash
keylab-bridge start -d
```

## Operation Modes

KeyLab Bridge has three operation modes. Switch between them by pressing **Context Button 4** on your KeyLab.

### Mixer Mode (Default)

Focused on mixing workflow.

| Control | Function |
|---------|----------|
| Faders 1-8 | Track volume for channels 1-8 |
| Encoders 1-8 | Pan for channels 1-8 |
| Encoder 9 | Master volume (if available) |
| Pads 1-8 | Toggle mute for channels 1-8 |
| Pads 9-16 | Toggle solo for channels 1-8 |
| Context 1 | Bank left (previous 8 channels) |
| Context 2 | Bank right (next 8 channels) |
| Context 4 | Switch to next mode |

**LCD Display**: Shows currently selected track name, volume (dB), pan position, and mute/solo status.

### Transport Mode

Focused on playback and timeline navigation.

| Control | Function |
|---------|----------|
| Play | Start/resume playback |
| Stop | Stop playback |
| Record | Toggle recording |
| Rewind | Rewind (hold for continuous) |
| Forward | Fast forward (hold for continuous) |
| Loop | Toggle loop mode |
| Jog Wheel | Timeline navigation |
| Pad 1 | Return to start |
| Pad 2 | Toggle loop |
| Context 1 | Previous marker |
| Context 2 | Next marker |
| Context 3 | Add marker |
| Context 4 | Switch to next mode |

**LCD Display**: Shows current mode and transport status.

### Plugin Mode

Focused on plugin parameter control and preset browsing.

| Control | Function |
|---------|----------|
| Encoders 1-8 | Plugin parameters (page-dependent) |
| Pad 1 | Previous preset |
| Pad 2 | Next preset |
| Context 1 | Previous parameter page |
| Context 2 | Next parameter page |
| Context 3 | Toggle plugin window |
| Context 4 | Switch to next mode |

**LCD Display**: Shows plugin name, current preset, and parameter page.

## Visual Feedback

### Transport LEDs

| LED | State | Color |
|-----|-------|-------|
| Play | Playing | Green |
| Play | Stopped | Dim white |
| Stop | Stopped | White |
| Stop | Playing | Dim white |
| Record | Recording | Red |
| Record | Not recording | Dim white |
| Loop | Loop enabled | Blue |
| Loop | Loop disabled | Dim white |

### Channel LEDs (Pads 1-8 in Mixer Mode)

| State | Color | Priority |
|-------|-------|----------|
| Record Armed | Red | Highest |
| Soloed | Yellow | High |
| Muted | Orange | Medium |
| Selected | Cyan | Low |
| Normal | Dim white | Lowest |

### Mode Indicator (Context Buttons)

| Mode | Button 1 | Button 2 | Button 3 | Button 4 |
|------|----------|----------|----------|----------|
| Mixer | Cyan | Dim | Dim | Dim |
| Transport | Dim | Green | Dim | Dim |
| Plugin | Dim | Dim | Purple | Dim |

## LCD Display

The KeyLab mk3's LCD display shows contextual information based on your current mode and actions.

### Track Information (Mixer Mode)

```
┌──────────────────┐
│    KeyLab Bridge │  ← Header
│                  │
│    Vocal Main    │  ← Track name
│  -6.2 dB  C   M  │  ← Level, Pan, Status
└──────────────────┘
```

### Mode Switch

When switching modes, the LCD briefly shows:

```
┌──────────────────┐
│    KeyLab Bridge │
│                  │
│    Mixer Mode    │
│   Faders: Volume │
└──────────────────┘
```

### Parameter Display (Plugin Mode)

```
┌──────────────────┐
│    Analog Lab    │  ← Plugin name
│                  │
│      Page 1      │
│   Filter Cutoff  │  ← Parameter name
└──────────────────┘
```

## Keyboard Shortcuts

While KeyLab Bridge is running in the terminal:

| Key | Action |
|-----|--------|
| Ctrl+C | Stop KeyLab Bridge |

## Tips and Tricks

### Quick Channel Selection

In Mixer mode, pressing Pad 1-8 toggles mute but also selects that channel for display on the LCD.

### Bank Navigation

Use Context 1/2 to navigate banks of 8 channels. The LCD will update to show the new channel range.

### Fader Pickup

KeyLab Bridge respects fader positions - moving a fader will only affect the DAW when the physical position crosses the current DAW value (soft takeover).

### Encoder Resolution

Encoders send relative values, making them ideal for precise pan and parameter adjustments without value jumps.

## Troubleshooting

### No Response from Controls

1. Check that KeyLab Bridge is running (`keylab-bridge start`)
2. Verify Studio One has Mackie Control configured
3. Try `keylab-bridge scan` to verify port detection

### LCD Not Updating

1. Ensure `show_track_names: true` in configuration
2. Check that Studio One is sending track information
3. Restart KeyLab Bridge

### LEDs Not Lighting

1. Run `keylab-bridge test-leds` to verify LED control works
2. Check your configuration for LED colors (values must be 0-127)
3. Ensure KeyLab is in DAW mode

See [troubleshooting.md](troubleshooting.md) for more solutions.
