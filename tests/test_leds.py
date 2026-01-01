"""Tests for LED controller module."""

import pytest

from keylab_bridge.display.leds import RGBColor, Colors


class TestRGBColor:
    """Tests for RGBColor class."""

    def test_basic_creation(self):
        """Test basic color creation."""
        color = RGBColor(127, 64, 0)

        assert color.r == 127
        assert color.g == 64
        assert color.b == 0

    def test_clamping_high(self):
        """Test that values above 127 are clamped."""
        color = RGBColor(200, 255, 150)

        assert color.r == 127
        assert color.g == 127
        assert color.b == 127

    def test_clamping_low(self):
        """Test that values below 0 are clamped."""
        color = RGBColor(-10, -50, -1)

        assert color.r == 0
        assert color.g == 0
        assert color.b == 0

    def test_from_hex(self):
        """Test creating color from hex string."""
        # #FF0000 (255, 0, 0) -> (127, 0, 0)
        color = RGBColor.from_hex("#FF0000")
        assert color.r == 127
        assert color.g == 0
        assert color.b == 0

        # Without #
        color = RGBColor.from_hex("00FF00")
        assert color.r == 0
        assert color.g == 127
        assert color.b == 0

    def test_off(self):
        """Test off (black) color."""
        color = RGBColor.off()

        assert color.r == 0
        assert color.g == 0
        assert color.b == 0

    def test_white(self):
        """Test white color."""
        color = RGBColor.white()

        assert color.r == 127
        assert color.g == 127
        assert color.b == 127

    def test_white_with_brightness(self):
        """Test white with custom brightness."""
        color = RGBColor.white(64)

        assert color.r == 64
        assert color.g == 64
        assert color.b == 64

    def test_dim(self):
        """Test dimming a color."""
        color = RGBColor(100, 100, 100)
        dimmed = color.dim(0.5)

        assert dimmed.r == 50
        assert dimmed.g == 50
        assert dimmed.b == 50

    def test_dim_extreme(self):
        """Test dimming to zero."""
        color = RGBColor(100, 100, 100)
        dimmed = color.dim(0.0)

        assert dimmed.r == 0
        assert dimmed.g == 0
        assert dimmed.b == 0


class TestColors:
    """Tests for predefined colors."""

    def test_basic_colors(self):
        """Test that predefined colors exist and have correct values."""
        assert Colors.RED.r == 127
        assert Colors.RED.g == 0
        assert Colors.RED.b == 0

        assert Colors.GREEN.r == 0
        assert Colors.GREEN.g == 127
        assert Colors.GREEN.b == 0

        assert Colors.BLUE.r == 0
        assert Colors.BLUE.g == 0
        assert Colors.BLUE.b == 127

    def test_mixed_colors(self):
        """Test mixed predefined colors."""
        assert Colors.YELLOW.r == 127
        assert Colors.YELLOW.g == 127
        assert Colors.YELLOW.b == 0

        assert Colors.ORANGE.r == 127
        assert Colors.ORANGE.g == 64
        assert Colors.ORANGE.b == 0

    def test_off_color(self):
        """Test OFF color is black."""
        assert Colors.OFF.r == 0
        assert Colors.OFF.g == 0
        assert Colors.OFF.b == 0
