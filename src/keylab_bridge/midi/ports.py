"""MIDI port detection and management."""

from dataclasses import dataclass

import mido
from loguru import logger


@dataclass
class PortInfo:
    """Information about a MIDI port."""

    name: str
    is_input: bool
    is_output: bool


class MidiPorts:
    """Manages MIDI port detection and connections."""

    # Known KeyLab mk3 port name patterns
    KEYLAB_DAW_PATTERNS = ["KeyLab mk3 DAW", "KeyLab 49 mk3 DAW", "KeyLab 61 mk3 DAW", "KeyLab 88 mk3 DAW"]
    KEYLAB_MIDI_PATTERNS = ["KeyLab mk3 MIDI", "KeyLab 49 mk3 MIDI", "KeyLab 61 mk3 MIDI", "KeyLab 88 mk3 MIDI"]

    def __init__(self) -> None:
        """Initialize port manager."""
        self._input_ports: dict[str, mido.ports.BaseInput] = {}
        self._output_ports: dict[str, mido.ports.BaseOutput] = {}

    @staticmethod
    def list_all() -> list[PortInfo]:
        """List all available MIDI ports.

        Returns:
            List of port information objects.
        """
        inputs = set(mido.get_input_names())
        outputs = set(mido.get_output_names())
        all_names = inputs | outputs

        ports = []
        for name in sorted(all_names):
            ports.append(PortInfo(
                name=name,
                is_input=name in inputs,
                is_output=name in outputs,
            ))

        return ports

    @classmethod
    def find_keylab_ports(cls) -> tuple[str | None, str | None]:
        """Find KeyLab mk3 DAW and MIDI ports.

        Returns:
            Tuple of (daw_port_name, midi_port_name), either can be None if not found.
        """
        inputs = mido.get_input_names()
        outputs = mido.get_output_names()

        daw_port = None
        midi_port = None

        # Find DAW port
        for pattern in cls.KEYLAB_DAW_PATTERNS:
            for port in inputs:
                if pattern in port:
                    if port in outputs:  # Must be bidirectional
                        daw_port = port
                        break
            if daw_port:
                break

        # Find MIDI port
        for pattern in cls.KEYLAB_MIDI_PATTERNS:
            for port in inputs:
                if pattern in port:
                    if port in outputs:  # Must be bidirectional
                        midi_port = port
                        break
            if midi_port:
                break

        return daw_port, midi_port

    def open_input(self, port_name: str) -> mido.ports.BaseInput:
        """Open a MIDI input port.

        Args:
            port_name: Name of the port to open.

        Returns:
            The opened input port.

        Raises:
            IOError: If port cannot be opened.
        """
        if port_name in self._input_ports:
            return self._input_ports[port_name]

        try:
            port = mido.open_input(port_name)
            self._input_ports[port_name] = port
            logger.info(f"Opened input port: {port_name}")
            return port
        except Exception as e:
            logger.error(f"Failed to open input port '{port_name}': {e}")
            raise IOError(f"Cannot open MIDI input port: {port_name}") from e

    def open_output(self, port_name: str) -> mido.ports.BaseOutput:
        """Open a MIDI output port.

        Args:
            port_name: Name of the port to open.

        Returns:
            The opened output port.

        Raises:
            IOError: If port cannot be opened.
        """
        if port_name in self._output_ports:
            return self._output_ports[port_name]

        try:
            port = mido.open_output(port_name)
            self._output_ports[port_name] = port
            logger.info(f"Opened output port: {port_name}")
            return port
        except Exception as e:
            logger.error(f"Failed to open output port '{port_name}': {e}")
            raise IOError(f"Cannot open MIDI output port: {port_name}") from e

    def close_all(self) -> None:
        """Close all open ports."""
        for name, port in self._input_ports.items():
            try:
                port.close()
                logger.debug(f"Closed input port: {name}")
            except Exception as e:
                logger.warning(f"Error closing input port '{name}': {e}")

        for name, port in self._output_ports.items():
            try:
                port.close()
                logger.debug(f"Closed output port: {name}")
            except Exception as e:
                logger.warning(f"Error closing output port '{name}': {e}")

        self._input_ports.clear()
        self._output_ports.clear()
        logger.info("All MIDI ports closed")

    def __enter__(self) -> "MidiPorts":
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit - close all ports."""
        self.close_all()
