"""Mixer control handler."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

import mido
from loguru import logger

if TYPE_CHECKING:
    from keylab_bridge.midi.keylab import KeyLabDevice
    from keylab_bridge.midi.mcu import MCUProtocol, TrackState
    from keylab_bridge.display.lcd import LCDDisplay
    from keylab_bridge.display.leds import LEDController


@dataclass
class MixerState:
    """Current mixer view state."""

    current_bank: int = 0  # Bank offset (0, 8, 16, ...)
    selected_channel: int = 0  # Currently selected channel (0-7)
    fader_touch: list[bool] | None = None  # Which faders are being touched

    def __post_init__(self) -> None:
        if self.fader_touch is None:
            self.fader_touch = [False] * 8


class MixerHandler:
    """Handles mixer control messages."""

    # KeyLab fader CC numbers (typically 73-80)
    FADER_CC_START = 73
    FADER_CC_END = 80

    # KeyLab encoder CC numbers (typically 16-24)
    ENCODER_CC_START = 16
    ENCODER_CC_END = 24

    # Fader resolution conversion
    FADER_7BIT_MAX = 127
    FADER_14BIT_MAX = 16383

    def __init__(
        self,
        device: "KeyLabDevice",
        mcu: "MCUProtocol",
        lcd: "LCDDisplay",
        leds: "LEDController",
    ) -> None:
        """Initialize mixer handler.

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
        self.state = MixerState()

        # Register for track updates
        self._mcu.set_on_track_update(self._on_track_update)

    def handle_message(self, msg: mido.Message) -> bool:
        """Handle incoming MIDI message.

        Args:
            msg: MIDI message to handle.

        Returns:
            True if message was handled.
        """
        if msg.type == "control_change":
            return self._handle_cc(msg)
        elif msg.type == "note_on":
            return self._handle_note(msg)

        return False

    def _handle_cc(self, msg: mido.Message) -> bool:
        """Handle CC message (faders, encoders)."""
        cc = msg.control
        value = msg.value

        # Fader movement
        if self.FADER_CC_START <= cc <= self.FADER_CC_END:
            channel = cc - self.FADER_CC_START
            if 0 <= channel <= 7:
                # Convert 7-bit to 14-bit for MCU
                value_14bit = (value * self.FADER_14BIT_MAX) // self.FADER_7BIT_MAX
                self._mcu.send_fader(channel, value_14bit)
                logger.debug(f"Fader {channel + 1}: {value}")
                return True

        # Encoder rotation (relative)
        if self.ENCODER_CC_START <= cc <= self.ENCODER_CC_END:
            channel = cc - self.ENCODER_CC_START
            if 0 <= channel <= 7:
                # Convert to relative delta
                # KeyLab sends 1-63 for CW, 65-127 for CCW
                if value < 64:
                    delta = value
                else:
                    delta = -(value - 64)

                self._mcu.send_vpot(channel, delta)
                logger.debug(f"Encoder {channel + 1}: delta={delta}")
                return True

        return False

    def _handle_note(self, msg: mido.Message) -> bool:
        """Handle note message (buttons)."""
        # Mute buttons (pads 1-8 in certain mode)
        # Solo buttons
        # Select buttons
        # This would depend on the specific KeyLab mapping

        return False

    def _on_track_update(self, channel: int, track: "TrackState") -> None:
        """Handle track state update from DAW.

        Args:
            channel: Channel index (0-7).
            track: Updated track state.
        """
        # Update encoder ring LED
        self._device.set_encoder_value(channel, track.pan_value)

        # Update pad LED for channel state
        self._leds.set_channel_states(
            channel,
            mute=track.mute,
            solo=track.solo,
            rec_arm=track.rec_arm,
            selected=track.selected,
        )

        # If this is the selected channel, update LCD
        if track.selected or channel == self.state.selected_channel:
            self.state.selected_channel = channel
            self._update_lcd(track)

    def _update_lcd(self, track: "TrackState") -> None:
        """Update LCD display with track info.

        Args:
            track: Track state to display.
        """
        # Convert fader value to dB
        # MCU fader range is 0-16383, map to dB scale
        if track.fader_value == 0:
            db = -float("inf")
        else:
            # Approximate dB scale (0 = -∞, 12288 = 0dB, 16383 = +6dB)
            normalized = track.fader_value / 16383
            if normalized < 0.75:  # Below unity
                db = 40 * (normalized / 0.75) - 40  # -40 to 0 dB
            else:  # Above unity
                db = 6 * ((normalized - 0.75) / 0.25)  # 0 to +6 dB

        self._lcd.show_track_info(
            track_name=track.name or f"Track {track.index + 1}",
            fader_db=db if db > -60 else -60,
            pan=track.pan_value,
            mute=track.mute,
            solo=track.solo,
        )

    def bank_left(self) -> None:
        """Move to previous bank of 8 channels."""
        self._mcu.send_bank_change("left")
        if self.state.current_bank >= 8:
            self.state.current_bank -= 8
            logger.info(f"Bank: channels {self.state.current_bank + 1}-{self.state.current_bank + 8}")

    def bank_right(self) -> None:
        """Move to next bank of 8 channels."""
        self._mcu.send_bank_change("right")
        self.state.current_bank += 8
        logger.info(f"Bank: channels {self.state.current_bank + 1}-{self.state.current_bank + 8}")

    def toggle_mute(self, channel: int) -> None:
        """Toggle mute for channel.

        Args:
            channel: Channel index (0-7).
        """
        self._mcu.send_channel_button(channel, "mute")
        self._mcu.send_channel_button(channel, "mute", pressed=False)

    def toggle_solo(self, channel: int) -> None:
        """Toggle solo for channel.

        Args:
            channel: Channel index (0-7).
        """
        self._mcu.send_channel_button(channel, "solo")
        self._mcu.send_channel_button(channel, "solo", pressed=False)

    def toggle_rec_arm(self, channel: int) -> None:
        """Toggle record arm for channel.

        Args:
            channel: Channel index (0-7).
        """
        self._mcu.send_channel_button(channel, "rec_arm")
        self._mcu.send_channel_button(channel, "rec_arm", pressed=False)

    def select_channel(self, channel: int) -> None:
        """Select a channel.

        Args:
            channel: Channel index (0-7).
        """
        self._mcu.send_channel_button(channel, "select")
        self._mcu.send_channel_button(channel, "select", pressed=False)
        self.state.selected_channel = channel
