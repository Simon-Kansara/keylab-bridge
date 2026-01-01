"""LCD display control for KeyLab mk3."""

from dataclasses import dataclass
from enum import IntEnum
from typing import TYPE_CHECKING

from loguru import logger

if TYPE_CHECKING:
    from keylab_bridge.midi.keylab import KeyLabDevice


class ScreenType(IntEnum):
    """LCD screen layout types."""

    SINGLE_LINE = 0x10  # 1L - Single line centered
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


class Icon(IntEnum):
    """Built-in LCD icons."""

    # DAW logos
    ABLETON = 0x00
    BITWIG = 0x01
    CUBASE = 0x02
    FL_STUDIO = 0x03
    LOGIC = 0x04
    STUDIO_ONE = 0x05
    REAPER = 0x06

    # Instruments
    PIANO = 0x10
    SYNTH = 0x11
    DRUMS = 0x12
    BASS = 0x13
    GUITAR = 0x14
    STRINGS = 0x15
    BRASS = 0x16
    ORGAN = 0x17

    # UI elements
    ARROW_LEFT = 0x20
    ARROW_RIGHT = 0x21
    ARROW_UP = 0x22
    ARROW_DOWN = 0x23
    CHECK = 0x24
    CROSS = 0x25
    GEAR = 0x26
    FOLDER = 0x27

    # Transport
    PLAY = 0x30
    STOP = 0x31
    RECORD = 0x32
    PAUSE = 0x33
    LOOP = 0x34
    METRONOME = 0x35


@dataclass
class FooterButton:
    """Footer button configuration."""

    text: str  # Max 7 characters
    icon: Icon | None = None


class LCDDisplay:
    """Controls the KeyLab mk3 LCD display."""

    MAX_LINE_LENGTH = 18
    MAX_BUTTON_TEXT = 7
    MAX_FOOTER_BUTTONS = 4

    # Arturia SysEx constants
    MANUFACTURER_ID = (0x00, 0x20, 0x6B)
    DEVICE_ID = 0x7F
    PRODUCT_ID = 0x42
    DISPLAY_CMD = 0x04

    def __init__(self, device: "KeyLabDevice") -> None:
        """Initialize LCD display controller.

        Args:
            device: KeyLab device instance for sending commands.
        """
        self._device = device
        self._current_header: str = ""
        self._current_line1: str = ""
        self._current_line2: str = ""

    def _truncate(self, text: str, max_length: int) -> str:
        """Truncate text to maximum length.

        Args:
            text: Text to truncate.
            max_length: Maximum allowed length.

        Returns:
            Truncated text.
        """
        if len(text) > max_length:
            return text[: max_length - 1] + "…" if max_length > 1 else text[:max_length]
        return text

    def _pad(self, text: str, length: int) -> str:
        """Pad text to exact length.

        Args:
            text: Text to pad.
            length: Desired length.

        Returns:
            Padded text.
        """
        return text.ljust(length)[:length]

    def _text_to_bytes(self, text: str) -> list[int]:
        """Convert text to ASCII bytes.

        Args:
            text: Text to convert.

        Returns:
            List of ASCII byte values.
        """
        return [ord(c) if ord(c) < 128 else ord("?") for c in text]

    def _send_sysex(self, data: list[int]) -> None:
        """Send SysEx message to device.

        Args:
            data: SysEx data (without F0/F7).
        """
        if not self._device._output_port or not self._device.is_connected:
            logger.warning("Cannot send LCD command: device not connected")
            return

        import mido

        sysex_data = [
            *self.MANUFACTURER_ID,
            self.DEVICE_ID,
            self.PRODUCT_ID,
            *data,
        ]

        try:
            msg = mido.Message("sysex", data=sysex_data)
            self._device._output_port.send(msg)
        except Exception as e:
            logger.error(f"Failed to send LCD command: {e}")

    def show_single_line(self, text: str, header: str | None = None) -> None:
        """Display single centered line.

        Args:
            text: Text to display (max 18 chars).
            header: Optional header text.
        """
        text = self._truncate(text, self.MAX_LINE_LENGTH)
        self._current_line1 = text

        data = [self.DISPLAY_CMD, 0x01, 0x60, ScreenType.SINGLE_LINE, 0x00]

        if header:
            header = self._truncate(header, self.MAX_LINE_LENGTH)
            self._current_header = header
            data.extend([0x02])  # Header flag
            data.extend(self._text_to_bytes(self._pad(header, self.MAX_LINE_LENGTH)))
            data.extend([0x00])

        data.extend(self._text_to_bytes(self._pad(text, self.MAX_LINE_LENGTH)))
        data.extend([0x00, 0x00])

        self._send_sysex(data)

    def show_two_lines(
        self,
        line1: str,
        line2: str,
        header: str | None = None,
        footer_buttons: list[FooterButton] | None = None,
    ) -> None:
        """Display two lines of text.

        Args:
            line1: First line text (max 18 chars).
            line2: Second line text (max 18 chars).
            header: Optional header text.
            footer_buttons: Optional list of footer buttons (max 4).
        """
        line1 = self._truncate(line1, self.MAX_LINE_LENGTH)
        line2 = self._truncate(line2, self.MAX_LINE_LENGTH)
        self._current_line1 = line1
        self._current_line2 = line2

        data = [self.DISPLAY_CMD, 0x01, 0x60, ScreenType.TWO_LINES, 0x00]

        # Add header if present
        if header:
            header = self._truncate(header, self.MAX_LINE_LENGTH)
            self._current_header = header
            data.extend([0x02])
            data.extend(self._text_to_bytes(self._pad(header, self.MAX_LINE_LENGTH)))
            data.extend([0x00])

        # Add lines
        data.extend(self._text_to_bytes(self._pad(line1, self.MAX_LINE_LENGTH)))
        data.extend([0x00])
        data.extend(self._text_to_bytes(self._pad(line2, self.MAX_LINE_LENGTH)))
        data.extend([0x00])

        # Add footer buttons if present
        if footer_buttons:
            data.extend([0x03])  # Footer flag
            for i, button in enumerate(footer_buttons[: self.MAX_FOOTER_BUTTONS]):
                btn_text = self._truncate(button.text, self.MAX_BUTTON_TEXT)
                data.extend(self._text_to_bytes(self._pad(btn_text, self.MAX_BUTTON_TEXT)))
                data.extend([0x00])

        data.extend([0x00])
        self._send_sysex(data)

    def show_with_icon(
        self,
        icon: Icon,
        line1: str,
        line2: str = "",
        large_icon: bool = True,
    ) -> None:
        """Display text with an icon.

        Args:
            icon: Icon to display.
            line1: First line text (max 18 chars).
            line2: Second line text (max 18 chars).
            large_icon: True for large icon, False for small.
        """
        screen_type = ScreenType.ICON_TWO_LINES if large_icon else ScreenType.SMALL_ICON_TWO_LINES

        line1 = self._truncate(line1, self.MAX_LINE_LENGTH)
        line2 = self._truncate(line2, self.MAX_LINE_LENGTH)

        data = [self.DISPLAY_CMD, 0x01, 0x60, screen_type, 0x00]
        data.extend([int(icon)])  # Icon ID
        data.extend(self._text_to_bytes(self._pad(line1, self.MAX_LINE_LENGTH)))
        data.extend([0x00])
        data.extend(self._text_to_bytes(self._pad(line2, self.MAX_LINE_LENGTH)))
        data.extend([0x00, 0x00])

        self._send_sysex(data)

    def show_knob_value(
        self,
        name: str,
        value: int,
        min_val: int = 0,
        max_val: int = 127,
    ) -> None:
        """Display knob/encoder value with visual indicator.

        Args:
            name: Parameter name (max 12 chars).
            value: Current value.
            min_val: Minimum value.
            max_val: Maximum value.
        """
        name = self._truncate(name, 12)
        normalized = int((value - min_val) / (max_val - min_val) * 127)
        normalized = max(0, min(127, normalized))

        data = [self.DISPLAY_CMD, 0x01, 0x60, ScreenType.KNOB_VIEW, 0x00]
        data.extend(self._text_to_bytes(self._pad(name, 12)))
        data.extend([0x00])
        data.extend([normalized])  # Visual position
        data.extend(self._text_to_bytes(str(value).rjust(5)))
        data.extend([0x00, 0x00])

        self._send_sysex(data)

    def show_fader_value(
        self,
        name: str,
        value: int,
        max_val: int = 127,
    ) -> None:
        """Display fader value with visual indicator.

        Args:
            name: Track/parameter name (max 12 chars).
            value: Current value (0-max_val).
            max_val: Maximum value.
        """
        name = self._truncate(name, 12)
        normalized = int(value / max_val * 127)
        normalized = max(0, min(127, normalized))

        data = [self.DISPLAY_CMD, 0x01, 0x60, ScreenType.FADER_VIEW, 0x00]
        data.extend(self._text_to_bytes(self._pad(name, 12)))
        data.extend([0x00])
        data.extend([normalized])  # Visual position
        data.extend([0x00, 0x00])

        self._send_sysex(data)

    def show_pan_value(self, name: str, value: int) -> None:
        """Display pan value with visual indicator.

        Args:
            name: Track name (max 12 chars).
            value: Pan value (0-127, 64 = center).
        """
        name = self._truncate(name, 12)
        value = max(0, min(127, value))

        # Format pan display
        if value == 64:
            pan_text = "  C  "
        elif value < 64:
            pan_text = f"L{64 - value:>3}"
        else:
            pan_text = f"R{value - 64:>3}"

        data = [self.DISPLAY_CMD, 0x01, 0x60, ScreenType.PAN_VIEW, 0x00]
        data.extend(self._text_to_bytes(self._pad(name, 12)))
        data.extend([0x00])
        data.extend([value])  # Visual position
        data.extend(self._text_to_bytes(pan_text))
        data.extend([0x00, 0x00])

        self._send_sysex(data)

    def clear(self) -> None:
        """Clear the display."""
        self.show_single_line("")
        self._current_header = ""
        self._current_line1 = ""
        self._current_line2 = ""

    def show_startup(self) -> None:
        """Show startup screen."""
        self.show_with_icon(
            Icon.STUDIO_ONE,
            "KeyLab Bridge",
            "Studio One",
            large_icon=True,
        )

    def show_track_info(
        self,
        track_name: str,
        fader_db: float,
        pan: int,
        mute: bool = False,
        solo: bool = False,
    ) -> None:
        """Show track information.

        Args:
            track_name: Name of the track.
            fader_db: Fader level in dB.
            pan: Pan value (0-127).
            mute: Mute state.
            solo: Solo state.
        """
        # Format dB display
        if fader_db <= -60:
            db_str = "-∞ dB"
        else:
            db_str = f"{fader_db:+.1f} dB"

        # Format pan
        if pan == 64:
            pan_str = "C"
        elif pan < 64:
            pan_str = f"L{64 - pan}"
        else:
            pan_str = f"R{pan - 64}"

        # Status indicators
        status = ""
        if mute:
            status += "M "
        if solo:
            status += "S"

        line2 = f"{db_str} {pan_str} {status}".strip()

        self.show_two_lines(
            self._truncate(track_name, self.MAX_LINE_LENGTH),
            self._truncate(line2, self.MAX_LINE_LENGTH),
        )
