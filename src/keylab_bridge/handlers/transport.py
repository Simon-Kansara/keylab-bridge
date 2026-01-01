"""Transport control handler."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

import mido
from loguru import logger

from keylab_bridge.midi.keylab import ButtonID

if TYPE_CHECKING:
    from keylab_bridge.midi.keylab import KeyLabDevice
    from keylab_bridge.midi.mcu import MCUProtocol
    from keylab_bridge.display.leds import LEDController


@dataclass
class TransportState:
    """Current transport state."""

    playing: bool = False
    recording: bool = False
    looping: bool = False
    rewinding: bool = False
    forwarding: bool = False


class TransportHandler:
    """Handles transport control messages."""

    # Map KeyLab button notes to transport commands
    BUTTON_MAP = {
        0x5E: "play",  # Note from KeyLab
        0x5D: "stop",
        0x5F: "record",
        0x5B: "rewind",
        0x5C: "forward",
        0x56: "loop",
    }

    def __init__(
        self,
        device: "KeyLabDevice",
        mcu: "MCUProtocol",
        leds: "LEDController",
    ) -> None:
        """Initialize transport handler.

        Args:
            device: KeyLab device instance.
            mcu: MCU protocol handler.
            leds: LED controller.
        """
        self._device = device
        self._mcu = mcu
        self._leds = leds
        self.state = TransportState()

    def handle_message(self, msg: mido.Message) -> bool:
        """Handle incoming MIDI message.

        Args:
            msg: MIDI message to handle.

        Returns:
            True if message was handled.
        """
        if msg.type not in ("note_on", "note_off"):
            return False

        if msg.note not in self.BUTTON_MAP:
            return False

        command = self.BUTTON_MAP[msg.note]
        pressed = msg.type == "note_on" and msg.velocity > 0

        logger.debug(f"Transport: {command} {'pressed' if pressed else 'released'}")

        # Forward to DAW via MCU
        self._mcu.send_transport(command, pressed)

        return True

    def update_from_daw(self, command: str, active: bool) -> None:
        """Update state from DAW feedback.

        Args:
            command: Transport command name.
            active: Whether the command is active.
        """
        if command == "play":
            self.state.playing = active
        elif command == "stop":
            self.state.playing = not active if active else self.state.playing
        elif command == "record":
            self.state.recording = active
        elif command == "loop":
            self.state.looping = active
        elif command == "rewind":
            self.state.rewinding = active
        elif command == "forward":
            self.state.forwarding = active

        # Update LEDs
        self._update_leds()

    def _update_leds(self) -> None:
        """Update transport button LEDs based on state."""
        self._leds.set_transport_state(
            playing=self.state.playing,
            recording=self.state.recording,
            looping=self.state.looping,
        )

    def play(self) -> None:
        """Send play command."""
        self._mcu.send_transport("play")

    def stop(self) -> None:
        """Send stop command."""
        self._mcu.send_transport("stop")

    def record(self) -> None:
        """Send record command."""
        self._mcu.send_transport("record")

    def toggle_loop(self) -> None:
        """Toggle loop mode."""
        self._mcu.send_transport("loop")

    def rewind(self, pressed: bool = True) -> None:
        """Send rewind command.

        Args:
            pressed: True for press, False for release.
        """
        self._mcu.send_transport("rewind", pressed)

    def forward(self, pressed: bool = True) -> None:
        """Send forward command.

        Args:
            pressed: True for press, False for release.
        """
        self._mcu.send_transport("forward", pressed)
