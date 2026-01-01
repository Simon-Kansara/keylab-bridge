"""Transport mode for KeyLab mk3."""

from typing import TYPE_CHECKING

import mido
from loguru import logger

if TYPE_CHECKING:
    from keylab_bridge.handlers.transport import TransportHandler
    from keylab_bridge.handlers.navigation import NavigationHandler
    from keylab_bridge.display.lcd import LCDDisplay
    from keylab_bridge.display.leds import LEDController


class TransportMode:
    """Transport mode - focused on playback control and timeline navigation."""

    NAME = "transport"

    def __init__(
        self,
        transport_handler: "TransportHandler",
        navigation_handler: "NavigationHandler",
        lcd: "LCDDisplay",
        leds: "LEDController",
    ) -> None:
        """Initialize transport mode.

        Args:
            transport_handler: Transport control handler.
            navigation_handler: Navigation control handler.
            lcd: LCD display controller.
            leds: LED controller.
        """
        self._transport = transport_handler
        self._navigation = navigation_handler
        self._lcd = lcd
        self._leds = leds
        self._active = False

    def activate(self) -> None:
        """Activate transport mode."""
        self._active = True
        logger.info("Transport mode activated")

        # Show mode on LCD
        self._lcd.show_two_lines(
            "Transport Mode",
            "Jog: Timeline",
            header="KeyLab Bridge",
        )

        # Set mode indicator
        self._leds.show_mode_indicator("transport")

    def deactivate(self) -> None:
        """Deactivate transport mode."""
        self._active = False
        logger.info("Transport mode deactivated")

    def handle_message(self, msg: mido.Message) -> bool:
        """Handle MIDI message in transport mode.

        Args:
            msg: MIDI message to handle.

        Returns:
            True if message was handled.
        """
        if not self._active:
            return False

        # Handle transport controls
        if self._transport.handle_message(msg):
            return True

        # Handle navigation
        if self._navigation.handle_message(msg):
            return True

        # Handle mode-specific controls
        if msg.type == "note_on" and msg.velocity > 0:
            # Pads for quick transport actions
            if msg.note == 0x24:  # Pad 1: Return to start
                self._transport.stop()
                self._transport.rewind()
                return True

            if msg.note == 0x25:  # Pad 2: Toggle loop
                self._transport.toggle_loop()
                return True

            if msg.note == 0x26:  # Pad 3: Toggle metronome (via key command)
                # Would need to send keyboard shortcut
                logger.debug("Metronome toggle requested")
                return True

            # Context buttons
            if msg.note == 0x1C:  # Context 1: Marker previous
                logger.debug("Previous marker")
                return True

            if msg.note == 0x1D:  # Context 2: Marker next
                logger.debug("Next marker")
                return True

            if msg.note == 0x1E:  # Context 3: Add marker
                logger.debug("Add marker")
                return True

        return False

    @property
    def is_active(self) -> bool:
        """Check if mode is active."""
        return self._active
