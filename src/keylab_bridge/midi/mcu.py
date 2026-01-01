"""Mackie Control Universal (MCU) protocol implementation."""

from dataclasses import dataclass
from enum import IntEnum
from typing import Callable

import mido
from loguru import logger


class MCUNote(IntEnum):
    """MCU button note numbers."""

    # Track controls (per channel, add channel offset 0-7)
    REC_ARM = 0x00  # 0-7 for channels 1-8
    SOLO = 0x08  # 8-15 for channels 1-8
    MUTE = 0x10  # 16-23 for channels 1-8
    SELECT = 0x18  # 24-31 for channels 1-8
    VPOT_PUSH = 0x20  # 32-39 for channels 1-8

    # Transport
    REWIND = 0x5B  # 91
    FORWARD = 0x5C  # 92
    STOP = 0x5D  # 93
    PLAY = 0x5E  # 94
    RECORD = 0x5F  # 95

    # Navigation
    BANK_LEFT = 0x2E  # 46
    BANK_RIGHT = 0x2F  # 47
    CHANNEL_LEFT = 0x30  # 48
    CHANNEL_RIGHT = 0x31  # 49

    # Modifiers
    SHIFT = 0x46  # 70
    OPTION = 0x47  # 71
    CONTROL = 0x48  # 72
    ALT = 0x49  # 73

    # Function
    F1 = 0x36  # 54
    F2 = 0x37  # 55
    F3 = 0x38  # 56
    F4 = 0x39  # 57
    F5 = 0x3A  # 58
    F6 = 0x3B  # 59
    F7 = 0x3C  # 60
    F8 = 0x3D  # 61

    # Additional
    LOOP = 0x56  # 86
    MARKER = 0x54  # 84
    NUDGE = 0x55  # 85
    DROP = 0x57  # 87


class MCUCC(IntEnum):
    """MCU Control Change numbers."""

    # V-Pots (encoders) - relative mode
    VPOT_1 = 0x10  # 16
    VPOT_2 = 0x11  # 17
    VPOT_3 = 0x12  # 18
    VPOT_4 = 0x13  # 19
    VPOT_5 = 0x14  # 20
    VPOT_6 = 0x15  # 21
    VPOT_7 = 0x16  # 22
    VPOT_8 = 0x17  # 23

    # Jog wheel
    JOG_WHEEL = 0x3C  # 60


@dataclass
class TrackState:
    """State of a single mixer track."""

    index: int  # 0-7 for visible tracks
    name: str = ""
    fader_value: int = 0  # 0-16383 (14-bit)
    pan_value: int = 64  # 0-127, 64 = center
    mute: bool = False
    solo: bool = False
    rec_arm: bool = False
    selected: bool = False
    vu_level: int = 0  # 0-14


class MCUProtocol:
    """Handles MCU protocol communication with Studio One."""

    def __init__(self) -> None:
        """Initialize MCU protocol handler."""
        self._input_port: mido.ports.BaseInput | None = None
        self._output_port: mido.ports.BaseOutput | None = None

        # Track state for 8 visible channels
        self.tracks: list[TrackState] = [TrackState(index=i) for i in range(8)]

        # Callbacks
        self._on_track_update: Callable[[int, TrackState], None] | None = None
        self._on_transport_update: Callable[[str, bool], None] | None = None

    def connect(
        self,
        input_port: mido.ports.BaseInput,
        output_port: mido.ports.BaseOutput,
    ) -> None:
        """Set up MCU connection ports.

        Args:
            input_port: MIDI input port from DAW.
            output_port: MIDI output port to DAW.
        """
        self._input_port = input_port
        self._output_port = output_port
        logger.info("MCU protocol connected")

    def disconnect(self) -> None:
        """Clean up MCU connection."""
        self._input_port = None
        self._output_port = None

    # --- Outgoing messages (to DAW) ---

    def send_note(self, note: MCUNote | int, velocity: int = 127) -> None:
        """Send a note on/off message.

        Args:
            note: MCU note number.
            velocity: 0 for note off, 127 for note on.
        """
        if not self._output_port:
            return

        msg_type = "note_on" if velocity > 0 else "note_off"
        msg = mido.Message(msg_type, note=int(note), velocity=velocity, channel=0)
        self._output_port.send(msg)

    def send_transport(self, command: str, pressed: bool = True) -> None:
        """Send transport control.

        Args:
            command: Transport command name (play, stop, record, rewind, forward).
            pressed: True for press, False for release.
        """
        notes = {
            "play": MCUNote.PLAY,
            "stop": MCUNote.STOP,
            "record": MCUNote.RECORD,
            "rewind": MCUNote.REWIND,
            "forward": MCUNote.FORWARD,
            "loop": MCUNote.LOOP,
        }

        if command.lower() in notes:
            self.send_note(notes[command.lower()], 127 if pressed else 0)

    def send_fader(self, channel: int, value: int) -> None:
        """Send fader position (14-bit).

        Args:
            channel: Channel index (0-7).
            value: Fader value (0-16383).
        """
        if not self._output_port or channel < 0 or channel > 7:
            return

        value = max(0, min(16383, value))

        # Pitch bend message for fader (14-bit resolution)
        msg = mido.Message(
            "pitchwheel",
            channel=channel,
            pitch=value - 8192,  # mido uses -8192 to 8191
        )
        self._output_port.send(msg)

    def send_vpot(self, channel: int, delta: int) -> None:
        """Send V-Pot (encoder) relative change.

        Args:
            channel: Channel index (0-7).
            delta: Relative change (-63 to +63).
        """
        if not self._output_port or channel < 0 or channel > 7:
            return

        # MCU relative mode: 0x01-0x3F = clockwise, 0x41-0x7F = counter-clockwise
        if delta > 0:
            value = min(0x3F, delta)
        else:
            value = 0x40 + min(0x3F, abs(delta))

        cc_number = MCUCC.VPOT_1 + channel
        msg = mido.Message("control_change", control=int(cc_number), value=value, channel=0)
        self._output_port.send(msg)

    def send_channel_button(self, channel: int, button: str, pressed: bool = True) -> None:
        """Send channel strip button press.

        Args:
            channel: Channel index (0-7).
            button: Button name (mute, solo, rec_arm, select).
            pressed: True for press, False for release.
        """
        base_notes = {
            "rec_arm": MCUNote.REC_ARM,
            "solo": MCUNote.SOLO,
            "mute": MCUNote.MUTE,
            "select": MCUNote.SELECT,
        }

        if button.lower() in base_notes and 0 <= channel <= 7:
            note = base_notes[button.lower()] + channel
            self.send_note(note, 127 if pressed else 0)

    def send_bank_change(self, direction: str) -> None:
        """Send bank left/right.

        Args:
            direction: 'left' or 'right'.
        """
        if direction.lower() == "left":
            self.send_note(MCUNote.BANK_LEFT)
        elif direction.lower() == "right":
            self.send_note(MCUNote.BANK_RIGHT)

    # --- Incoming messages (from DAW) ---

    def process_message(self, msg: mido.Message) -> None:
        """Process incoming MCU message from DAW.

        Args:
            msg: MIDI message to process.
        """
        if msg.type == "pitchwheel":
            # Fader position feedback
            channel = msg.channel
            if 0 <= channel <= 7:
                value = msg.pitch + 8192  # Convert from -8192..8191 to 0..16383
                self.tracks[channel].fader_value = value
                self._notify_track_update(channel)

        elif msg.type == "note_on":
            self._process_note_feedback(msg.note, msg.velocity > 0)

        elif msg.type == "control_change":
            self._process_cc_feedback(msg.control, msg.value)

        elif msg.type == "sysex":
            self._process_sysex(msg.data)

    def _process_note_feedback(self, note: int, on: bool) -> None:
        """Process note on/off feedback from DAW."""
        # Track button states
        for channel in range(8):
            if note == MCUNote.REC_ARM + channel:
                self.tracks[channel].rec_arm = on
                self._notify_track_update(channel)
            elif note == MCUNote.SOLO + channel:
                self.tracks[channel].solo = on
                self._notify_track_update(channel)
            elif note == MCUNote.MUTE + channel:
                self.tracks[channel].mute = on
                self._notify_track_update(channel)
            elif note == MCUNote.SELECT + channel:
                self.tracks[channel].selected = on
                self._notify_track_update(channel)

        # Transport state
        transport_notes = {
            MCUNote.PLAY: "play",
            MCUNote.STOP: "stop",
            MCUNote.RECORD: "record",
            MCUNote.REWIND: "rewind",
            MCUNote.FORWARD: "forward",
            MCUNote.LOOP: "loop",
        }

        if note in transport_notes and self._on_transport_update:
            self._on_transport_update(transport_notes[note], on)

    def _process_cc_feedback(self, cc: int, value: int) -> None:
        """Process CC feedback from DAW."""
        # V-Pot ring LEDs (CC 48-55)
        if 48 <= cc <= 55:
            channel = cc - 48
            self.tracks[channel].pan_value = value
            self._notify_track_update(channel)

    def _process_sysex(self, data: tuple[int, ...]) -> None:
        """Process SysEx feedback (LCD text, etc.)."""
        # MCU SysEx for LCD: F0 00 00 66 14 12 [offset] [text...] F7
        if len(data) >= 7 and data[0:4] == (0x00, 0x00, 0x66, 0x14):
            if data[4] == 0x12:  # LCD update
                offset = data[5]
                text_bytes = data[6:]
                text = bytes(text_bytes).decode("ascii", errors="replace").rstrip()

                # Parse track names (first row: chars 0-55, 7 chars per track)
                if offset < 56:
                    channel = offset // 7
                    if 0 <= channel <= 7:
                        start = (channel * 7) - offset
                        if start >= 0:
                            self.tracks[channel].name = text[:7].strip()
                            self._notify_track_update(channel)

    def _notify_track_update(self, channel: int) -> None:
        """Notify callback of track state change."""
        if self._on_track_update and 0 <= channel <= 7:
            self._on_track_update(channel, self.tracks[channel])

    def set_on_track_update(
        self, callback: Callable[[int, TrackState], None] | None
    ) -> None:
        """Set callback for track state updates.

        Args:
            callback: Function called with (channel, TrackState) on updates.
        """
        self._on_track_update = callback

    def set_on_transport_update(
        self, callback: Callable[[str, bool], None] | None
    ) -> None:
        """Set callback for transport state updates.

        Args:
            callback: Function called with (command_name, is_active) on updates.
        """
        self._on_transport_update = callback

    def poll_messages(self) -> list[mido.Message]:
        """Poll for pending messages from DAW.

        Returns:
            List of processed messages.
        """
        if not self._input_port:
            return []

        messages = []
        for msg in self._input_port.iter_pending():
            messages.append(msg)
            self.process_message(msg)

        return messages
