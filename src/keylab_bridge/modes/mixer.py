"""Mixer mode for KeyLab mk3."""

from typing import TYPE_CHECKING

import mido
from loguru import logger

if TYPE_CHECKING:
    from keylab_bridge.handlers.mixer import MixerHandler
    from keylab_bridge.handlers.transport import TransportHandler
    from keylab_bridge.display.lcd import LCDDisplay
    from keylab_bridge.display.leds import LEDController, Colors


class MixerMode:
    """Mixer mode - faders control track volumes, encoders control pan."""

    NAME = "mixer"

    def __init__(
        self,
        mixer_handler: "MixerHandler",
        transport_handler: "TransportHandler",
        lcd: "LCDDisplay",
        leds: "LEDController",
    ) -> None:
        """Initialize mixer mode.

        Args:
            mixer_handler: Mixer control handler.
            transport_handler: Transport control handler.
            lcd: LCD display controller.
            leds: LED controller.
        """
        self._mixer = mixer_handler
        self._transport = transport_handler
        self._lcd = lcd
        self._leds = leds
        self._active = False

    def activate(self) -> None:
        """Activate mixer mode."""
        self._active = True
        logger.info("Mixer mode activated")

        # Show mode on LCD
        self._lcd.show_two_lines(
            "Mixer Mode",
            "Faders: Volume",
            header="KeyLab Bridge",
        )

        # Set mode indicator on context buttons
        self._leds.show_mode_indicator("mixer")

    def deactivate(self) -> None:
        """Deactivate mixer mode."""
        self._active = False
        logger.info("Mixer mode deactivated")

    def handle_message(self, msg: mido.Message) -> bool:
        """Handle MIDI message in mixer mode.

        Args:
            msg: MIDI message to handle.

        Returns:
            True if message was handled.
        """
        if not self._active:
            return False

        # Handle transport (always active)
        if self._transport.handle_message(msg):
            return True

        # Handle mixer controls
        if self._mixer.handle_message(msg):
            return True

        # Handle mode-specific controls
        if msg.type == "note_on" and msg.velocity > 0:
            # Pads 1-8: Toggle mute for channels 1-8
            if 0x24 <= msg.note <= 0x2B:
                channel = msg.note - 0x24
                self._mixer.toggle_mute(channel)
                return True

            # Pads 9-16: Toggle solo for channels 1-8
            if 0x2C <= msg.note <= 0x33:
                channel = msg.note - 0x2C
                self._mixer.toggle_solo(channel)
                return True

            # Context buttons for bank navigation
            if msg.note == 0x1C:  # Context 1
                self._mixer.bank_left()
                return True
            if msg.note == 0x1D:  # Context 2
                self._mixer.bank_right()
                return True

        return False

    @property
    def is_active(self) -> bool:
        """Check if mode is active."""
        return self._active
