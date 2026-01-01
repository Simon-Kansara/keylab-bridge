"""Plugin mode for KeyLab mk3."""

from typing import TYPE_CHECKING

import mido
from loguru import logger

if TYPE_CHECKING:
    from keylab_bridge.handlers.transport import TransportHandler
    from keylab_bridge.handlers.navigation import NavigationHandler
    from keylab_bridge.midi.keylab import KeyLabDevice
    from keylab_bridge.display.lcd import LCDDisplay
    from keylab_bridge.display.leds import LEDController


class PluginMode:
    """Plugin mode - encoders control plugin parameters, focused on Analog Lab."""

    NAME = "plugin"

    def __init__(
        self,
        device: "KeyLabDevice",
        transport_handler: "TransportHandler",
        navigation_handler: "NavigationHandler",
        lcd: "LCDDisplay",
        leds: "LEDController",
    ) -> None:
        """Initialize plugin mode.

        Args:
            device: KeyLab device instance.
            transport_handler: Transport control handler.
            navigation_handler: Navigation control handler.
            lcd: LCD display controller.
            leds: LED controller.
        """
        self._device = device
        self._transport = transport_handler
        self._navigation = navigation_handler
        self._lcd = lcd
        self._leds = leds
        self._active = False

        # Current plugin state
        self._current_plugin: str = ""
        self._current_preset: str = ""
        self._parameter_page: int = 0

    def activate(self) -> None:
        """Activate plugin mode."""
        self._active = True
        logger.info("Plugin mode activated")

        # Show mode on LCD
        self._lcd.show_two_lines(
            "Plugin Mode",
            "Encoders: Params",
            header="KeyLab Bridge",
        )

        # Set mode indicator
        self._leds.show_mode_indicator("plugin")

    def deactivate(self) -> None:
        """Deactivate plugin mode."""
        self._active = False
        logger.info("Plugin mode deactivated")

    def handle_message(self, msg: mido.Message) -> bool:
        """Handle MIDI message in plugin mode.

        Args:
            msg: MIDI message to handle.

        Returns:
            True if message was handled.
        """
        if not self._active:
            return False

        # Transport always active
        if self._transport.handle_message(msg):
            return True

        # Handle encoder for plugin parameters
        if msg.type == "control_change":
            if 16 <= msg.control <= 24:  # Encoders 1-9
                encoder = msg.control - 16
                value = msg.value

                # Convert to delta
                if value < 64:
                    delta = value
                else:
                    delta = -(value - 64)

                self._handle_parameter_change(encoder, delta)
                return True

        # Handle mode-specific controls
        if msg.type == "note_on" and msg.velocity > 0:
            # Pads for preset browsing
            if msg.note == 0x24:  # Pad 1: Previous preset
                self._previous_preset()
                return True

            if msg.note == 0x25:  # Pad 2: Next preset
                self._next_preset()
                return True

            # Context buttons for parameter pages
            if msg.note == 0x1C:  # Context 1: Previous parameter page
                self._parameter_page = max(0, self._parameter_page - 1)
                self._update_parameter_page()
                return True

            if msg.note == 0x1D:  # Context 2: Next parameter page
                self._parameter_page += 1
                self._update_parameter_page()
                return True

            if msg.note == 0x1E:  # Context 3: Toggle plugin window
                logger.debug("Toggle plugin window")
                return True

        return False

    def _handle_parameter_change(self, encoder: int, delta: int) -> None:
        """Handle parameter change from encoder.

        Args:
            encoder: Encoder index (0-8).
            delta: Change delta.
        """
        param_index = self._parameter_page * 8 + encoder
        logger.debug(f"Parameter {param_index} changed by {delta}")

        # In a real implementation, this would send CC to the plugin
        # or use Studio One's Control Link system

    def _previous_preset(self) -> None:
        """Navigate to previous preset."""
        logger.debug("Previous preset")
        # This would send a program change or specific CC

    def _next_preset(self) -> None:
        """Navigate to next preset."""
        logger.debug("Next preset")
        # This would send a program change or specific CC

    def _update_parameter_page(self) -> None:
        """Update display for current parameter page."""
        self._lcd.show_two_lines(
            f"Page {self._parameter_page + 1}",
            "Encoders: Params",
            header=self._current_plugin or "Plugin Mode",
        )
        logger.debug(f"Parameter page: {self._parameter_page}")

    def set_plugin_info(self, plugin_name: str, preset_name: str = "") -> None:
        """Set current plugin information.

        Args:
            plugin_name: Name of the active plugin.
            preset_name: Name of the current preset.
        """
        self._current_plugin = plugin_name
        self._current_preset = preset_name

        if self._active:
            line2 = preset_name if preset_name else "Encoders: Params"
            self._lcd.show_two_lines(
                f"Page {self._parameter_page + 1}",
                line2,
                header=plugin_name,
            )

    @property
    def is_active(self) -> bool:
        """Check if mode is active."""
        return self._active
