"""KeyLab mk3 SysEx communication protocol."""

from dataclasses import dataclass
from enum import IntEnum
from typing import Callable

import mido
from loguru import logger


class SysExCommand(IntEnum):
    """KeyLab mk3 SysEx command types."""

    DAW_CONNECT = 0x02
    DISPLAY = 0x04
    PRESET = 0x21


class ButtonID(IntEnum):
    """KeyLab mk3 button identifiers for LED control."""

    # Transport
    PLAY = 0x58
    STOP = 0x59
    RECORD = 0x5A
    LOOP = 0x56
    REWIND = 0x5B
    FORWARD = 0x5C

    # Navigation
    PREV = 0x54
    NEXT = 0x55

    # Context buttons
    CONTEXT_1 = 0x1C
    CONTEXT_2 = 0x1D
    CONTEXT_3 = 0x1E
    CONTEXT_4 = 0x1F

    # Pads (1-16)
    PAD_1 = 0x24
    PAD_2 = 0x25
    PAD_3 = 0x26
    PAD_4 = 0x27
    PAD_5 = 0x28
    PAD_6 = 0x29
    PAD_7 = 0x2A
    PAD_8 = 0x2B
    PAD_9 = 0x2C
    PAD_10 = 0x2D
    PAD_11 = 0x2E
    PAD_12 = 0x2F
    PAD_13 = 0x30
    PAD_14 = 0x31
    PAD_15 = 0x32
    PAD_16 = 0x33


class ScreenType(IntEnum):
    """LCD screen layout types."""

    SINGLE_LINE_CENTERED = 0x10  # 1L - Single line centered
    TWO_LINES = 0x11  # 2L - Two lines
    TWO_LINES_SMALL = 0x12  # 2LS - Two lines, smaller font
    HEADER_TWO_LINES = 0x13  # B2L - Header + two lines
    PARAM_TWO_LINES = 0x14  # P2L - Parameter view
    KNOB_VIEW = 0x15  # K - Knob/encoder view
    FADER_VIEW = 0x16  # F - Fader view
    PAN_VIEW = 0x17  # P - Pan view
    ICON_TWO_LINES = 0x18  # LI2L - Large icon + two lines
    SMALL_ICON_TWO_LINES = 0x19  # TI2L - Small icon + two lines
    FIRST_LINE_CENTERED = 0x1A  # F1L - First line centered


@dataclass
class KeyLabDevice:
    """Represents a KeyLab mk3 device connection."""

    # Arturia manufacturer ID
    MANUFACTURER_ID = (0x00, 0x20, 0x6B)
    # Device ID (0x7F = broadcast)
    DEVICE_ID = 0x7F
    # Product ID for KeyLab mk3
    PRODUCT_ID = 0x42

    _input_port: mido.ports.BaseInput | None = None
    _output_port: mido.ports.BaseOutput | None = None
    _is_connected: bool = False
    _message_callback: Callable[[mido.Message], None] | None = None

    def connect(
        self,
        input_port: mido.ports.BaseInput,
        output_port: mido.ports.BaseOutput,
    ) -> bool:
        """Connect to KeyLab mk3 and activate DAW mode.

        Args:
            input_port: MIDI input port for receiving messages.
            output_port: MIDI output port for sending messages.

        Returns:
            True if connection successful.
        """
        self._input_port = input_port
        self._output_port = output_port

        # Send DAW mode activation
        # F0 00 20 6B 7F 42 02 0F 40 5A 01 F7
        sysex_data = [
            *self.MANUFACTURER_ID,
            self.DEVICE_ID,
            self.PRODUCT_ID,
            SysExCommand.DAW_CONNECT,
            0x0F, 0x40, 0x5A,
            0x01,  # Enable DAW mode
        ]

        try:
            msg = mido.Message("sysex", data=sysex_data)
            self._output_port.send(msg)
            self._is_connected = True
            logger.info("KeyLab mk3 DAW mode activated")
            return True
        except Exception as e:
            logger.error(f"Failed to activate DAW mode: {e}")
            return False

    def disconnect(self) -> None:
        """Disconnect from KeyLab mk3 and deactivate DAW mode."""
        if not self._output_port:
            return

        # Send DAW mode deactivation
        # F0 00 20 6B 7F 42 02 0F 40 5A 00 F7
        sysex_data = [
            *self.MANUFACTURER_ID,
            self.DEVICE_ID,
            self.PRODUCT_ID,
            SysExCommand.DAW_CONNECT,
            0x0F, 0x40, 0x5A,
            0x00,  # Disable DAW mode
        ]

        try:
            msg = mido.Message("sysex", data=sysex_data)
            self._output_port.send(msg)
            logger.info("KeyLab mk3 DAW mode deactivated")
        except Exception as e:
            logger.warning(f"Failed to deactivate DAW mode: {e}")

        self._is_connected = False
        self._input_port = None
        self._output_port = None

    def set_led(self, button_id: ButtonID | int, r: int, g: int, b: int) -> None:
        """Set LED color for a button.

        Args:
            button_id: Button identifier.
            r: Red value (0-127).
            g: Green value (0-127).
            b: Blue value (0-127).
        """
        if not self._output_port or not self._is_connected:
            logger.warning("Cannot set LED: not connected")
            return

        # Clamp values to valid range
        r = max(0, min(127, r))
        g = max(0, min(127, g))
        b = max(0, min(127, b))

        # F0 00 20 6B 7F 42 04 01 16 [button_id] [r] [g] [b] F7
        sysex_data = [
            *self.MANUFACTURER_ID,
            self.DEVICE_ID,
            self.PRODUCT_ID,
            SysExCommand.DISPLAY,
            0x01, 0x16,
            int(button_id),
            r, g, b,
        ]

        try:
            msg = mido.Message("sysex", data=sysex_data)
            self._output_port.send(msg)
        except Exception as e:
            logger.error(f"Failed to set LED: {e}")

    def set_encoder_value(self, encoder_index: int, value: int) -> None:
        """Synchronize encoder ring LED position.

        Args:
            encoder_index: Encoder index (0-8 for encoders 1-9).
            value: Position value (0-127).
        """
        if not self._output_port or not self._is_connected:
            return

        # Encoder indices: 0x03, 0x05, 0x07, 0x09, 0x0B (increments by 2)
        knob_index = 0x03 + (encoder_index * 2)
        value = max(0, min(127, value))

        # F0 00 20 6B 7F 42 02 0F 40 [knob_index] [value] F7
        sysex_data = [
            *self.MANUFACTURER_ID,
            self.DEVICE_ID,
            self.PRODUCT_ID,
            SysExCommand.DAW_CONNECT,
            0x0F, 0x40,
            knob_index,
            value,
        ]

        try:
            msg = mido.Message("sysex", data=sysex_data)
            self._output_port.send(msg)
        except Exception as e:
            logger.error(f"Failed to set encoder value: {e}")

    def _build_sysex_prefix(self) -> list[int]:
        """Build common SysEx prefix."""
        return [
            *self.MANUFACTURER_ID,
            self.DEVICE_ID,
            self.PRODUCT_ID,
        ]

    @property
    def is_connected(self) -> bool:
        """Check if device is connected."""
        return self._is_connected

    def set_message_callback(self, callback: Callable[[mido.Message], None]) -> None:
        """Set callback for incoming MIDI messages.

        Args:
            callback: Function to call with each received message.
        """
        self._message_callback = callback

    def poll_messages(self) -> list[mido.Message]:
        """Poll for pending MIDI messages.

        Returns:
            List of received messages.
        """
        if not self._input_port:
            return []

        messages = []
        for msg in self._input_port.iter_pending():
            messages.append(msg)
            if self._message_callback:
                self._message_callback(msg)

        return messages
