"""Tests for configuration module."""

from pathlib import Path
import tempfile

import pytest

from keylab_bridge.config import Config, MidiConfig, DisplayConfig, LEDConfig


class TestConfig:
    """Tests for Config class."""

    def test_default_config(self):
        """Test default configuration values."""
        config = Config()

        assert config.debug is False
        assert config.log_level == "INFO"
        assert config.midi.auto_detect is True
        assert config.display.show_track_names is True
        assert config.leds.play_color == (0, 127, 0)

    def test_load_nonexistent_file(self):
        """Test loading from nonexistent file returns defaults."""
        config = Config.load(Path("/nonexistent/path/config.yaml"))

        assert config.debug is False
        assert config.midi.auto_detect is True

    def test_load_from_yaml(self):
        """Test loading configuration from YAML file."""
        yaml_content = """
midi:
  keylab_daw_port: "Test Port"
  auto_detect: false
display:
  show_track_names: false
  default_brightness: 64
leds:
  play_color: [64, 64, 64]
debug: true
log_level: "DEBUG"
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            f.write(yaml_content)
            f.flush()

            config = Config.load(Path(f.name))

            assert config.midi.keylab_daw_port == "Test Port"
            assert config.midi.auto_detect is False
            assert config.display.show_track_names is False
            assert config.display.default_brightness == 64
            assert config.leds.play_color == (64, 64, 64)
            assert config.debug is True
            assert config.log_level == "DEBUG"

    def test_save_config(self):
        """Test saving configuration to YAML file."""
        config = Config(
            midi=MidiConfig(keylab_daw_port="My Port"),
            display=DisplayConfig(default_brightness=100),
            leds=LEDConfig(play_color=(100, 50, 25)),
            debug=True,
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "test_config.yaml"
            config.save(config_path)

            # Reload and verify
            loaded = Config.load(config_path)
            assert loaded.midi.keylab_daw_port == "My Port"
            assert loaded.display.default_brightness == 100
            assert loaded.leds.play_color == (100, 50, 25)
            assert loaded.debug is True


class TestMidiConfig:
    """Tests for MidiConfig class."""

    def test_defaults(self):
        """Test default MIDI configuration."""
        config = MidiConfig()

        assert config.keylab_daw_port == "KeyLab mk3 DAW"
        assert config.keylab_midi_port == "KeyLab mk3 MIDI"
        assert config.auto_detect is True


class TestDisplayConfig:
    """Tests for DisplayConfig class."""

    def test_defaults(self):
        """Test default display configuration."""
        config = DisplayConfig()

        assert config.show_track_names is True
        assert config.show_vu_meters is True
        assert config.default_brightness == 127
        assert config.idle_timeout_seconds == 300


class TestLEDConfig:
    """Tests for LEDConfig class."""

    def test_defaults(self):
        """Test default LED configuration."""
        config = LEDConfig()

        assert config.play_color == (0, 127, 0)
        assert config.stop_color == (127, 0, 0)
        assert config.record_color == (127, 0, 0)
        assert config.default_color == (40, 40, 40)
