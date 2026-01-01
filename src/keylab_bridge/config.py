"""Configuration management for KeyLab Bridge."""

import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from loguru import logger


def get_default_config_dir() -> Path:
    """Get the default configuration directory based on OS.

    Returns:
        Path to the configuration directory.
    """
    if sys.platform == "win32":
        # Windows: %APPDATA%\keylab-bridge
        appdata = os.environ.get("APPDATA")
        if appdata:
            return Path(appdata) / "keylab-bridge"
        return Path.home() / "AppData" / "Roaming" / "keylab-bridge"
    else:
        # macOS/Linux: ~/.keylab-bridge
        return Path.home() / ".keylab-bridge"


def get_default_config_path() -> Path:
    """Get the default configuration file path.

    Returns:
        Path to the configuration file.
    """
    return get_default_config_dir() / "config.yaml"


@dataclass
class MidiConfig:
    """MIDI port configuration."""

    keylab_daw_port: str = "KeyLab mk3 DAW"
    keylab_midi_port: str = "KeyLab mk3 MIDI"
    mcu_port: str = "KeyLab mk3 DAW"  # MCU messages go through DAW port
    auto_detect: bool = True


@dataclass
class DisplayConfig:
    """LCD display configuration."""

    show_track_names: bool = True
    show_vu_meters: bool = True
    default_brightness: int = 127
    idle_timeout_seconds: int = 300  # 5 minutes


@dataclass
class LEDConfig:
    """LED color configuration."""

    play_color: tuple[int, int, int] = (0, 127, 0)  # Green
    stop_color: tuple[int, int, int] = (127, 0, 0)  # Red
    record_color: tuple[int, int, int] = (127, 0, 0)  # Red
    mute_color: tuple[int, int, int] = (127, 80, 0)  # Orange
    solo_color: tuple[int, int, int] = (127, 127, 0)  # Yellow
    arm_color: tuple[int, int, int] = (127, 0, 0)  # Red
    default_color: tuple[int, int, int] = (40, 40, 40)  # Dim white


@dataclass
class Config:
    """Main configuration container."""

    midi: MidiConfig = field(default_factory=MidiConfig)
    display: DisplayConfig = field(default_factory=DisplayConfig)
    leds: LEDConfig = field(default_factory=LEDConfig)
    debug: bool = False
    log_level: str = "INFO"

    @classmethod
    def load(cls, config_path: Path | None = None) -> "Config":
        """Load configuration from YAML file.

        Args:
            config_path: Path to configuration file. If None, uses default config.

        Returns:
            Loaded configuration object.
        """
        if config_path is None:
            logger.info("Using default configuration")
            return cls()

        if not config_path.exists():
            logger.warning(f"Config file not found: {config_path}, using defaults")
            return cls()

        try:
            with open(config_path) as f:
                data = yaml.safe_load(f) or {}

            return cls._from_dict(data)
        except Exception as e:
            logger.error(f"Failed to load config: {e}, using defaults")
            return cls()

    @classmethod
    def _from_dict(cls, data: dict[str, Any]) -> "Config":
        """Create config from dictionary."""
        midi_data = data.get("midi", {})
        display_data = data.get("display", {})
        led_data = data.get("leds", {})

        # Parse LED colors from lists to tuples
        for key in ["play_color", "stop_color", "record_color", "mute_color",
                    "solo_color", "arm_color", "default_color"]:
            if key in led_data and isinstance(led_data[key], list):
                led_data[key] = tuple(led_data[key])

        return cls(
            midi=MidiConfig(**midi_data) if midi_data else MidiConfig(),
            display=DisplayConfig(**display_data) if display_data else DisplayConfig(),
            leds=LEDConfig(**led_data) if led_data else LEDConfig(),
            debug=data.get("debug", False),
            log_level=data.get("log_level", "INFO"),
        )

    def save(self, config_path: Path) -> None:
        """Save configuration to YAML file.

        Args:
            config_path: Path where to save the configuration.
        """
        data = {
            "midi": {
                "keylab_daw_port": self.midi.keylab_daw_port,
                "keylab_midi_port": self.midi.keylab_midi_port,
                "mcu_port": self.midi.mcu_port,
                "auto_detect": self.midi.auto_detect,
            },
            "display": {
                "show_track_names": self.display.show_track_names,
                "show_vu_meters": self.display.show_vu_meters,
                "default_brightness": self.display.default_brightness,
                "idle_timeout_seconds": self.display.idle_timeout_seconds,
            },
            "leds": {
                "play_color": list(self.leds.play_color),
                "stop_color": list(self.leds.stop_color),
                "record_color": list(self.leds.record_color),
                "mute_color": list(self.leds.mute_color),
                "solo_color": list(self.leds.solo_color),
                "arm_color": list(self.leds.arm_color),
                "default_color": list(self.leds.default_color),
            },
            "debug": self.debug,
            "log_level": self.log_level,
        }

        config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(config_path, "w") as f:
            yaml.dump(data, f, default_flow_style=False, sort_keys=False)

        logger.info(f"Configuration saved to {config_path}")
