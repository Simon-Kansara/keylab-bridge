"""Main entry point and CLI for KeyLab Bridge."""

import signal
import sys
import time
from pathlib import Path
from typing import NoReturn

import click
from loguru import logger

from keylab_bridge import __version__
from keylab_bridge.config import Config, get_default_config_path
from keylab_bridge.midi.ports import MidiPorts
from keylab_bridge.midi.keylab import KeyLabDevice
from keylab_bridge.midi.mcu import MCUProtocol
from keylab_bridge.display.lcd import LCDDisplay
from keylab_bridge.display.leds import LEDController, Colors
from keylab_bridge.handlers.transport import TransportHandler
from keylab_bridge.handlers.mixer import MixerHandler
from keylab_bridge.handlers.navigation import NavigationHandler
from keylab_bridge.modes.mixer import MixerMode
from keylab_bridge.modes.transport import TransportMode
from keylab_bridge.modes.plugin import PluginMode


class Bridge:
    """Main bridge application."""

    def __init__(self, config: Config) -> None:
        """Initialize bridge.

        Args:
            config: Configuration object.
        """
        self.config = config
        self._running = False

        # Components
        self._ports = MidiPorts()
        self._device = KeyLabDevice()
        self._mcu = MCUProtocol()

        # Will be initialized in start()
        self._lcd: LCDDisplay | None = None
        self._leds: LEDController | None = None
        self._transport_handler: TransportHandler | None = None
        self._mixer_handler: MixerHandler | None = None
        self._navigation_handler: NavigationHandler | None = None

        # Modes
        self._mixer_mode: MixerMode | None = None
        self._transport_mode: TransportMode | None = None
        self._plugin_mode: PluginMode | None = None
        self._current_mode: str = "mixer"

    def start(self) -> None:
        """Start the bridge."""
        logger.info(f"KeyLab Bridge v{__version__} starting...")

        # Find and connect to KeyLab
        daw_port, midi_port = MidiPorts.find_keylab_ports()

        if not daw_port:
            logger.error("KeyLab mk3 not found. Please connect your controller.")
            raise RuntimeError("KeyLab mk3 not found")

        logger.info(f"Found KeyLab: DAW={daw_port}, MIDI={midi_port}")

        # Open ports
        input_port = self._ports.open_input(daw_port)
        output_port = self._ports.open_output(daw_port)

        # Connect device
        if not self._device.connect(input_port, output_port):
            raise RuntimeError("Failed to connect to KeyLab")

        # Connect MCU (same ports for now)
        self._mcu.connect(input_port, output_port)

        # Initialize display and LEDs
        self._lcd = LCDDisplay(self._device)
        self._leds = LEDController(self._device)

        # Initialize handlers
        self._transport_handler = TransportHandler(self._device, self._mcu, self._leds)
        self._mixer_handler = MixerHandler(self._device, self._mcu, self._lcd, self._leds)
        self._navigation_handler = NavigationHandler(self._device, self._mcu, self._lcd, self._leds)

        # Initialize modes
        self._mixer_mode = MixerMode(
            self._mixer_handler, self._transport_handler, self._lcd, self._leds
        )
        self._transport_mode = TransportMode(
            self._transport_handler, self._navigation_handler, self._lcd, self._leds
        )
        self._plugin_mode = PluginMode(
            self._device, self._transport_handler, self._navigation_handler, self._lcd, self._leds
        )

        # Set up transport state callback
        self._mcu.set_on_transport_update(self._on_transport_update)

        # Show startup screen
        self._lcd.show_startup()
        self._leds.clear_all()

        # Activate default mode
        self._mixer_mode.activate()
        self._current_mode = "mixer"

        self._running = True
        logger.info("Bridge started successfully")

    def stop(self) -> None:
        """Stop the bridge."""
        logger.info("Stopping bridge...")
        self._running = False

        # Clear display
        if self._lcd:
            self._lcd.clear()

        # Turn off LEDs
        if self._leds:
            self._leds.clear_all()

        # Disconnect device
        self._device.disconnect()
        self._mcu.disconnect()

        # Close ports
        self._ports.close_all()

        logger.info("Bridge stopped")

    def run(self) -> None:
        """Run the main event loop."""
        logger.info("Entering main loop...")

        try:
            while self._running:
                # Poll for messages from KeyLab
                for msg in self._device.poll_messages():
                    self._handle_keylab_message(msg)

                # Poll for messages from DAW
                self._mcu.poll_messages()

                # Small delay to prevent CPU spinning
                time.sleep(0.001)

        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt")

    def _handle_keylab_message(self, msg) -> None:
        """Handle message from KeyLab.

        Args:
            msg: MIDI message.
        """
        # Check for mode switch (could be a specific button combination)
        if self._check_mode_switch(msg):
            return

        # Route to current mode
        if self._current_mode == "mixer" and self._mixer_mode:
            self._mixer_mode.handle_message(msg)
        elif self._current_mode == "transport" and self._transport_mode:
            self._transport_mode.handle_message(msg)
        elif self._current_mode == "plugin" and self._plugin_mode:
            self._plugin_mode.handle_message(msg)

    def _check_mode_switch(self, msg) -> bool:
        """Check if message triggers a mode switch.

        Args:
            msg: MIDI message.

        Returns:
            True if mode was switched.
        """
        if msg.type != "note_on" or msg.velocity == 0:
            return False

        # Context button 4 cycles modes
        if msg.note == 0x1F:  # Context 4
            self._cycle_mode()
            return True

        return False

    def _cycle_mode(self) -> None:
        """Cycle to next mode."""
        modes = ["mixer", "transport", "plugin"]
        current_index = modes.index(self._current_mode)
        next_index = (current_index + 1) % len(modes)
        next_mode = modes[next_index]

        # Deactivate current mode
        if self._current_mode == "mixer" and self._mixer_mode:
            self._mixer_mode.deactivate()
        elif self._current_mode == "transport" and self._transport_mode:
            self._transport_mode.deactivate()
        elif self._current_mode == "plugin" and self._plugin_mode:
            self._plugin_mode.deactivate()

        # Activate new mode
        self._current_mode = next_mode
        if next_mode == "mixer" and self._mixer_mode:
            self._mixer_mode.activate()
        elif next_mode == "transport" and self._transport_mode:
            self._transport_mode.activate()
        elif next_mode == "plugin" and self._plugin_mode:
            self._plugin_mode.activate()

        logger.info(f"Switched to {next_mode} mode")

    def _on_transport_update(self, command: str, active: bool) -> None:
        """Handle transport state update from DAW.

        Args:
            command: Transport command.
            active: Whether active.
        """
        if self._transport_handler:
            self._transport_handler.update_from_daw(command, active)


# CLI Commands

@click.group()
@click.version_option(version=__version__)
def cli() -> None:
    """KeyLab Bridge - Arturia KeyLab mk3 integration for Studio One."""
    pass


@cli.command()
@click.option(
    "-c", "--config",
    type=click.Path(path_type=Path),
    help="Path to configuration file",
)
@click.option(
    "-d", "--debug",
    is_flag=True,
    help="Enable debug logging",
)
def start(config: Path | None, debug: bool) -> None:
    """Start the KeyLab Bridge."""
    # Configure logging
    logger.remove()
    level = "DEBUG" if debug else "INFO"
    logger.add(sys.stderr, level=level, format="<level>{level: <8}</level> | {message}")

    # Find config file
    if config is None:
        default_path = get_default_config_path()
        if default_path.exists():
            config = default_path
            logger.info(f"Using config: {config}")

    # Load config
    cfg = Config.load(config)
    if debug:
        cfg.debug = True

    # Create and run bridge
    bridge = Bridge(cfg)

    # Handle signals
    def signal_handler(signum, frame) -> NoReturn:
        logger.info(f"Received signal {signum}")
        bridge.stop()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    try:
        bridge.start()
        bridge.run()
    except Exception as e:
        logger.error(f"Error: {e}")
        if debug:
            raise
        sys.exit(1)
    finally:
        bridge.stop()


@cli.command()
def scan() -> None:
    """Scan for available MIDI ports."""
    click.echo("Scanning MIDI ports...\n")

    ports = MidiPorts.list_all()

    if not ports:
        click.echo("No MIDI ports found.")
        return

    click.echo("Available MIDI ports:")
    click.echo("-" * 50)

    for port in ports:
        direction = []
        if port.is_input:
            direction.append("IN")
        if port.is_output:
            direction.append("OUT")

        click.echo(f"  {port.name}")
        click.echo(f"    Direction: {', '.join(direction)}")

    click.echo()

    # Try to find KeyLab
    daw_port, midi_port = MidiPorts.find_keylab_ports()

    if daw_port:
        click.echo(f"KeyLab mk3 found!")
        click.echo(f"  DAW Port:  {daw_port}")
        click.echo(f"  MIDI Port: {midi_port or 'Not found'}")
    else:
        click.echo("KeyLab mk3 not detected.")
        click.echo("Make sure your controller is connected and in DAW mode.")


@cli.command("test-lcd")
@click.option(
    "--message",
    "-m",
    default="Hello KeyLab!",
    help="Message to display",
)
def test_lcd(message: str) -> None:
    """Test LCD display."""
    logger.remove()
    logger.add(sys.stderr, level="INFO", format="<level>{level: <8}</level> | {message}")

    # Find KeyLab
    daw_port, _ = MidiPorts.find_keylab_ports()

    if not daw_port:
        click.echo("KeyLab mk3 not found. Please connect your controller.")
        return

    ports = MidiPorts()

    try:
        input_port = ports.open_input(daw_port)
        output_port = ports.open_output(daw_port)

        device = KeyLabDevice()
        if not device.connect(input_port, output_port):
            click.echo("Failed to connect to KeyLab")
            return

        lcd = LCDDisplay(device)

        click.echo(f"Sending message: {message}")
        lcd.show_two_lines(
            message[:18],
            "Test successful!",
            header="KeyLab Bridge",
        )

        click.echo("Message sent! Check your KeyLab display.")
        click.echo("Press Ctrl+C to exit...")

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass

        device.disconnect()

    finally:
        ports.close_all()


@cli.command("test-leds")
def test_leds() -> None:
    """Test LED control."""
    logger.remove()
    logger.add(sys.stderr, level="INFO", format="<level>{level: <8}</level> | {message}")

    daw_port, _ = MidiPorts.find_keylab_ports()

    if not daw_port:
        click.echo("KeyLab mk3 not found.")
        return

    ports = MidiPorts()

    try:
        input_port = ports.open_input(daw_port)
        output_port = ports.open_output(daw_port)

        device = KeyLabDevice()
        if not device.connect(input_port, output_port):
            click.echo("Failed to connect to KeyLab")
            return

        leds = LEDController(device)

        click.echo("Testing LED colors...")

        # Test transport buttons
        click.echo("  Transport buttons: Play=Green, Stop=Red, Record=Red")
        leds.set_transport_state(playing=True, recording=True)
        time.sleep(1)

        # Test pads with rainbow colors
        click.echo("  Pads: Rainbow pattern")
        rainbow = [
            Colors.RED, Colors.ORANGE, Colors.YELLOW, Colors.GREEN,
            Colors.CYAN, Colors.BLUE, Colors.PURPLE, Colors.MAGENTA,
            Colors.RED, Colors.ORANGE, Colors.YELLOW, Colors.GREEN,
            Colors.CYAN, Colors.BLUE, Colors.PURPLE, Colors.MAGENTA,
        ]
        for i, color in enumerate(rainbow):
            leds.set_pad(i, color)
            time.sleep(0.1)

        click.echo("LED test complete! Press Ctrl+C to exit...")

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass

        leds.clear_all()
        device.disconnect()

    finally:
        ports.close_all()


if __name__ == "__main__":
    cli()
