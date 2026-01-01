"""LED control for KeyLab mk3 buttons and pads."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from loguru import logger

from keylab_bridge.midi.keylab import ButtonID

if TYPE_CHECKING:
    from keylab_bridge.midi.keylab import KeyLabDevice


@dataclass
class RGBColor:
    """RGB color value (0-127 per channel)."""

    r: int
    g: int
    b: int

    def __post_init__(self) -> None:
        """Clamp values to valid range."""
        self.r = max(0, min(127, self.r))
        self.g = max(0, min(127, self.g))
        self.b = max(0, min(127, self.b))

    @classmethod
    def from_hex(cls, hex_color: str) -> "RGBColor":
        """Create color from hex string.

        Args:
            hex_color: Hex color string (e.g., "#FF0000" or "FF0000").

        Returns:
            RGBColor instance.
        """
        hex_color = hex_color.lstrip("#")
        r = int(hex_color[0:2], 16) >> 1  # Convert 0-255 to 0-127
        g = int(hex_color[2:4], 16) >> 1
        b = int(hex_color[4:6], 16) >> 1
        return cls(r, g, b)

    @classmethod
    def off(cls) -> "RGBColor":
        """Return off (black) color."""
        return cls(0, 0, 0)

    @classmethod
    def white(cls, brightness: int = 127) -> "RGBColor":
        """Return white color at given brightness."""
        return cls(brightness, brightness, brightness)

    def dim(self, factor: float = 0.5) -> "RGBColor":
        """Return dimmed version of color.

        Args:
            factor: Dim factor (0.0 to 1.0).

        Returns:
            Dimmed color.
        """
        return RGBColor(
            int(self.r * factor),
            int(self.g * factor),
            int(self.b * factor),
        )


# Predefined colors
class Colors:
    """Predefined color constants."""

    OFF = RGBColor(0, 0, 0)
    WHITE = RGBColor(127, 127, 127)
    RED = RGBColor(127, 0, 0)
    GREEN = RGBColor(0, 127, 0)
    BLUE = RGBColor(0, 0, 127)
    YELLOW = RGBColor(127, 127, 0)
    CYAN = RGBColor(0, 127, 127)
    MAGENTA = RGBColor(127, 0, 127)
    ORANGE = RGBColor(127, 64, 0)
    PINK = RGBColor(127, 32, 64)
    PURPLE = RGBColor(64, 0, 127)
    DIM_WHITE = RGBColor(32, 32, 32)


class LEDController:
    """Controls KeyLab mk3 button and pad LEDs."""

    def __init__(self, device: "KeyLabDevice") -> None:
        """Initialize LED controller.

        Args:
            device: KeyLab device instance.
        """
        self._device = device

        # Track current LED states
        self._button_colors: dict[ButtonID, RGBColor] = {}
        self._pad_colors: list[RGBColor] = [Colors.OFF] * 16

    def set_button(self, button: ButtonID, color: RGBColor) -> None:
        """Set button LED color.

        Args:
            button: Button identifier.
            color: RGB color to set.
        """
        self._button_colors[button] = color
        self._device.set_led(button, color.r, color.g, color.b)

    def set_pad(self, pad_index: int, color: RGBColor) -> None:
        """Set pad LED color.

        Args:
            pad_index: Pad index (0-15).
            color: RGB color to set.
        """
        if 0 <= pad_index <= 15:
            self._pad_colors[pad_index] = color
            button_id = ButtonID.PAD_1 + pad_index
            self._device.set_led(button_id, color.r, color.g, color.b)

    def set_all_pads(self, color: RGBColor) -> None:
        """Set all pads to same color.

        Args:
            color: RGB color to set.
        """
        for i in range(16):
            self.set_pad(i, color)

    def clear_all(self) -> None:
        """Turn off all LEDs."""
        # Clear transport buttons
        for button in [
            ButtonID.PLAY,
            ButtonID.STOP,
            ButtonID.RECORD,
            ButtonID.LOOP,
            ButtonID.REWIND,
            ButtonID.FORWARD,
            ButtonID.PREV,
            ButtonID.NEXT,
        ]:
            self.set_button(button, Colors.OFF)

        # Clear context buttons
        for button in [
            ButtonID.CONTEXT_1,
            ButtonID.CONTEXT_2,
            ButtonID.CONTEXT_3,
            ButtonID.CONTEXT_4,
        ]:
            self.set_button(button, Colors.OFF)

        # Clear pads
        self.set_all_pads(Colors.OFF)

    def set_transport_state(
        self,
        playing: bool = False,
        recording: bool = False,
        looping: bool = False,
    ) -> None:
        """Set transport button LED states.

        Args:
            playing: True if playing.
            recording: True if recording.
            looping: True if loop enabled.
        """
        # Play button
        if playing:
            self.set_button(ButtonID.PLAY, Colors.GREEN)
            self.set_button(ButtonID.STOP, Colors.DIM_WHITE)
        else:
            self.set_button(ButtonID.PLAY, Colors.DIM_WHITE)
            self.set_button(ButtonID.STOP, Colors.WHITE)

        # Record button
        if recording:
            self.set_button(ButtonID.RECORD, Colors.RED)
        else:
            self.set_button(ButtonID.RECORD, Colors.DIM_WHITE)

        # Loop button
        if looping:
            self.set_button(ButtonID.LOOP, Colors.BLUE)
        else:
            self.set_button(ButtonID.LOOP, Colors.DIM_WHITE)

    def set_channel_states(
        self,
        channel: int,
        mute: bool = False,
        solo: bool = False,
        rec_arm: bool = False,
        selected: bool = False,
    ) -> None:
        """Set pad LEDs for channel state.

        Uses pads 1-8 for channel 1-8 indicators.

        Args:
            channel: Channel index (0-7).
            mute: Mute state.
            solo: Solo state.
            rec_arm: Record arm state.
            selected: Selected state.
        """
        if channel < 0 or channel > 7:
            return

        # Determine color based on state (priority: rec_arm > solo > mute > selected)
        if rec_arm:
            color = Colors.RED
        elif solo:
            color = Colors.YELLOW
        elif mute:
            color = Colors.ORANGE.dim(0.7)
        elif selected:
            color = Colors.CYAN
        else:
            color = Colors.DIM_WHITE

        self.set_pad(channel, color)

    def flash_button(self, button: ButtonID, color: RGBColor, count: int = 3) -> None:
        """Flash a button LED (visual feedback).

        Note: This is a blocking operation. Consider using async for production.

        Args:
            button: Button to flash.
            color: Color to flash.
            count: Number of flashes.
        """
        import time

        original = self._button_colors.get(button, Colors.OFF)

        for _ in range(count):
            self.set_button(button, color)
            time.sleep(0.1)
            self.set_button(button, Colors.OFF)
            time.sleep(0.1)

        self.set_button(button, original)

    def set_context_buttons(
        self,
        button1_color: RGBColor | None = None,
        button2_color: RGBColor | None = None,
        button3_color: RGBColor | None = None,
        button4_color: RGBColor | None = None,
    ) -> None:
        """Set context button colors.

        Args:
            button1_color: Color for context button 1.
            button2_color: Color for context button 2.
            button3_color: Color for context button 3.
            button4_color: Color for context button 4.
        """
        if button1_color:
            self.set_button(ButtonID.CONTEXT_1, button1_color)
        if button2_color:
            self.set_button(ButtonID.CONTEXT_2, button2_color)
        if button3_color:
            self.set_button(ButtonID.CONTEXT_3, button3_color)
        if button4_color:
            self.set_button(ButtonID.CONTEXT_4, button4_color)

    def show_mode_indicator(self, mode: str) -> None:
        """Show mode indicator on context buttons.

        Args:
            mode: Mode name ("mixer", "transport", "plugin").
        """
        mode_colors = {
            "mixer": (Colors.CYAN, Colors.DIM_WHITE, Colors.DIM_WHITE, Colors.DIM_WHITE),
            "transport": (Colors.DIM_WHITE, Colors.GREEN, Colors.DIM_WHITE, Colors.DIM_WHITE),
            "plugin": (Colors.DIM_WHITE, Colors.DIM_WHITE, Colors.PURPLE, Colors.DIM_WHITE),
        }

        colors = mode_colors.get(mode.lower(), (Colors.DIM_WHITE,) * 4)
        self.set_context_buttons(*colors)
