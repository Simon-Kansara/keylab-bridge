"""Navigation control handler."""

from enum import Enum, auto
from typing import TYPE_CHECKING

import mido
from loguru import logger

if TYPE_CHECKING:
    from keylab_bridge.midi.keylab import KeyLabDevice
    from keylab_bridge.midi.mcu import MCUProtocol
    from keylab_bridge.display.lcd import LCDDisplay
    from keylab_bridge.display.leds import LEDController


class NavigationTarget(Enum):
    """What the navigation controls target."""

    TRACKS = auto()  # Navigate between tracks
    PLUGINS = auto()  # Navigate plugin parameters
    PRESETS = auto()  # Navigate presets
    MARKERS = auto()  # Navigate markers


class NavigationHandler:
    """Handles navigation control messages."""

    # KeyLab navigation button notes
    NAV_PREV = 0x54
    NAV_NEXT = 0x55
    JOG_CC = 0x3C  # Jog wheel CC

    def __init__(
        self,
        device: "KeyLabDevice",
        mcu: "MCUProtocol",
        lcd: "LCDDisplay",
        leds: "LEDController",
    ) -> None:
        """Initialize navigation handler.

        Args:
            device: KeyLab device instance.
            mcu: MCU protocol handler.
            lcd: LCD display controller.
            leds: LED controller.
        """
        self._device = device
        self._mcu = mcu
        self._lcd = lcd
        self._leds = leds

        self.target = NavigationTarget.TRACKS
        self._jog_accumulator = 0

    def handle_message(self, msg: mido.Message) -> bool:
        """Handle incoming MIDI message.

        Args:
            msg: MIDI message to handle.

        Returns:
            True if message was handled.
        """
        if msg.type == "note_on" and msg.velocity > 0:
            if msg.note == self.NAV_PREV:
                self._navigate_prev()
                return True
            elif msg.note == self.NAV_NEXT:
                self._navigate_next()
                return True

        if msg.type == "control_change" and msg.control == self.JOG_CC:
            self._handle_jog(msg.value)
            return True

        return False

    def _navigate_prev(self) -> None:
        """Navigate to previous item."""
        if self.target == NavigationTarget.TRACKS:
            self._mcu.send_note(0x30)  # Channel left
            self._mcu.send_note(0x30, 0)
            logger.debug("Navigate: previous track")

        elif self.target == NavigationTarget.PLUGINS:
            # Plugin navigation would require additional implementation
            logger.debug("Navigate: previous plugin parameter")

        elif self.target == NavigationTarget.PRESETS:
            logger.debug("Navigate: previous preset")

        elif self.target == NavigationTarget.MARKERS:
            self._mcu.send_note(0x54)  # Marker
            self._mcu.send_note(0x54, 0)
            logger.debug("Navigate: previous marker")

    def _navigate_next(self) -> None:
        """Navigate to next item."""
        if self.target == NavigationTarget.TRACKS:
            self._mcu.send_note(0x31)  # Channel right
            self._mcu.send_note(0x31, 0)
            logger.debug("Navigate: next track")

        elif self.target == NavigationTarget.PLUGINS:
            logger.debug("Navigate: next plugin parameter")

        elif self.target == NavigationTarget.PRESETS:
            logger.debug("Navigate: next preset")

        elif self.target == NavigationTarget.MARKERS:
            self._mcu.send_note(0x55)  # Nudge
            self._mcu.send_note(0x55, 0)
            logger.debug("Navigate: next marker")

    def _handle_jog(self, value: int) -> None:
        """Handle jog wheel rotation.

        Args:
            value: Jog wheel value (relative).
        """
        # Convert to delta
        if value < 64:
            delta = value
        else:
            delta = -(value - 64)

        self._jog_accumulator += delta

        # Send MCU jog command
        self._mcu.send_note(0x3C, value)  # Jog wheel
        logger.debug(f"Jog: delta={delta}, accumulated={self._jog_accumulator}")

    def set_target(self, target: NavigationTarget) -> None:
        """Set navigation target.

        Args:
            target: New navigation target.
        """
        self.target = target
        logger.info(f"Navigation target: {target.name}")

        # Update LCD to show current mode
        self._lcd.show_single_line(f"Nav: {target.name}", header="Navigation")

    def bank_left(self) -> None:
        """Navigate one bank (8 tracks) left."""
        self._mcu.send_bank_change("left")
        logger.debug("Navigate: bank left")

    def bank_right(self) -> None:
        """Navigate one bank (8 tracks) right."""
        self._mcu.send_bank_change("right")
        logger.debug("Navigate: bank right")

    def zoom_horizontal(self, delta: int) -> None:
        """Zoom horizontally.

        Args:
            delta: Zoom amount (positive = zoom in, negative = zoom out).
        """
        # This would require additional MCU or keyboard commands
        logger.debug(f"Zoom horizontal: {delta}")

    def zoom_vertical(self, delta: int) -> None:
        """Zoom vertically.

        Args:
            delta: Zoom amount (positive = zoom in, negative = zoom out).
        """
        logger.debug(f"Zoom vertical: {delta}")

    def scroll_timeline(self, delta: int) -> None:
        """Scroll timeline.

        Args:
            delta: Scroll amount (positive = right, negative = left).
        """
        # Use jog wheel for timeline scrolling
        if delta > 0:
            for _ in range(min(abs(delta), 10)):
                self._mcu.send_note(0x3C, 0x01)  # CW
        else:
            for _ in range(min(abs(delta), 10)):
                self._mcu.send_note(0x3C, 0x41)  # CCW
