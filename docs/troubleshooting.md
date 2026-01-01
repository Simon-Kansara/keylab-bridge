# Troubleshooting Guide

This guide helps resolve common issues with KeyLab Bridge.

## Connection Issues

### "KeyLab mk3 not found"

**Symptoms**: `keylab-bridge scan` shows no KeyLab ports.

**Solutions**:

1. **Check USB connection**
   - Disconnect and reconnect the USB cable
   - Try a different USB port
   - Try a different USB cable

2. **Check DAW mode in MIDI Control Center**
   - Open Arturia MIDI Control Center
   - Select KeyLab mk3
   - Verify DAW mode is enabled
   - Click "Store" to save settings

3. **Restart MIDI services (macOS)**
   ```bash
   sudo killall -9 coreaudiod
   ```

4. **Check for conflicting applications**
   - Close other DAWs or MIDI applications
   - Close Arturia software (Analog Lab, etc.)

### "Failed to connect to KeyLab"

**Symptoms**: KeyLab is found but connection fails.

**Solutions**:

1. **Check for port conflicts**
   - Another application may have the port open
   - Close all MIDI applications and retry

2. **Verify DAW protocol**
   - In MIDI Control Center, ensure DAW Protocol is "Mackie" or "Both"
   - Not "HUI" only

3. **Reset KeyLab**
   - Power cycle the KeyLab (unplug USB, wait 5 seconds, replug)

## Studio One Integration

### No Response from Faders/Encoders

**Symptoms**: Moving controls on KeyLab doesn't affect Studio One.

**Solutions**:

1. **Verify Mackie Control setup in Studio One**
   - Preferences → External Devices
   - Check "Mackie Control" is listed
   - Verify Receive From: "KeyLab mk3 DAW"
   - Verify Send To: "KeyLab mk3 DAW"

2. **Check MIDI port assignment**
   - The port must be the DAW port, not the MIDI port

3. **Test without KeyLab Bridge**
   - Stop KeyLab Bridge
   - Check if Studio One responds to KeyLab directly
   - If yes, there may be a configuration issue

### Transport Works but Faders Don't

**Symptoms**: Play/Stop work but volume faders have no effect.

**Solutions**:

1. **Check mode**
   - Ensure you're in Mixer mode (Context 4 to cycle modes)
   - LCD should show "Mixer Mode"

2. **Bank position**
   - You may be on a bank with no tracks
   - Press Context 1 to go to first bank

3. **Fader assignment in Studio One**
   - Verify tracks are not locked or hidden

### No Track Names on LCD

**Symptoms**: LCD shows generic names like "Track 1" instead of actual names.

**Solutions**:

1. **Enable in configuration**
   ```yaml
   display:
     show_track_names: true
   ```

2. **Check MCU text display in Studio One**
   - Some versions may not send track names
   - Update Studio One to latest version

## Display Issues

### LCD Shows Nothing

**Symptoms**: KeyLab LCD is blank or shows wrong content.

**Solutions**:

1. **Test LCD directly**
   ```bash
   keylab-bridge test-lcd -m "Test"
   ```

2. **Check SysEx compatibility**
   - The KeyLab mk3 may have different SysEx than Essential mk3
   - Enable debug mode to see SysEx messages:
   ```bash
   keylab-bridge start -d
   ```

3. **Reset KeyLab**
   - Power cycle the unit

### LCD Shows Garbled Text

**Symptoms**: LCD displays corrupted characters.

**Solutions**:

1. **Character encoding**
   - Only ASCII characters are supported
   - Non-ASCII characters will appear as "?"

2. **Text too long**
   - Maximum 18 characters per line
   - Longer text is truncated

## LED Issues

### LEDs Not Lighting Up

**Symptoms**: Button LEDs remain off or wrong color.

**Solutions**:

1. **Test LEDs**
   ```bash
   keylab-bridge test-leds
   ```

2. **Check color values in config**
   - Values must be 0-127, not 0-255
   - Example: `[127, 64, 0]` not `[255, 128, 0]`

3. **Verify DAW mode**
   - LEDs only work in DAW mode

### Wrong LED Colors

**Symptoms**: Colors appear different than configured.

**Solutions**:

1. **Check value range**
   - Convert from 0-255 to 0-127: divide by 2

2. **Color mixing**
   - KeyLab LED color reproduction may vary
   - Test and adjust values

## Performance Issues

### High CPU Usage

**Symptoms**: `keylab-bridge` uses excessive CPU.

**Solutions**:

1. **Reduce polling rate**
   - Currently hardcoded, future versions may have config option

2. **Disable VU meters**
   ```yaml
   display:
     show_vu_meters: false
   ```

### Latency/Delayed Response

**Symptoms**: Controls feel sluggish.

**Solutions**:

1. **Check USB connection**
   - Use a USB hub with sufficient power
   - Avoid long USB cables

2. **Close unnecessary applications**
   - Reduce system load

3. **Disable debug logging**
   ```yaml
   debug: false
   log_level: "WARNING"
   ```

## Getting Help

### Debug Information

When reporting issues, include debug output:

```bash
keylab-bridge start -d 2>&1 | tee keylab-debug.log
```

### Version Information

```bash
keylab-bridge --version
python3 --version
```

### MIDI Port Information

```bash
keylab-bridge scan
```

### System Information

```bash
uname -a
sw_vers  # macOS only
```

## Known Limitations

1. **KeyLab mk3 vs Essential mk3**
   - SysEx commands are based on Essential mk3 documentation
   - Some features may not work on the full KeyLab mk3

2. **No Plugin Parameter Names**
   - Studio One doesn't send plugin parameter names via MCU
   - Only generic "Parameter 1, 2, 3..." displayed

3. **Single Instance Only**
   - Only one KeyLab Bridge instance can run at a time
   - Each instance locks the MIDI ports

4. **No Hot-Reload**
   - Configuration changes require restart
