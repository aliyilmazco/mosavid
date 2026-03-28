"""Tests for effects.text_overlay module."""

import numpy as np
import pytest

from effects.text_overlay import TextOverlay


@pytest.fixture
def overlay():
    """A fresh TextOverlay instance."""
    return TextOverlay()


@pytest.fixture
def frame():
    """A 200x300 BGR frame."""
    return np.zeros((200, 300, 3), dtype=np.uint8)


# ---------------------------------------------------------------------------
# Adding titles
# ---------------------------------------------------------------------------


class TestAddTitle:
    def test_add_title_no_crash(self, overlay):
        """Adding a title should not raise any exception."""
        overlay.add_title("Hello World", position="top_center", duration=5.0)
        assert len(overlay.entries) == 1

    def test_add_title_stores_entry(self, overlay):
        """The added entry should have the correct text and position."""
        overlay.add_title("Test", position="bottom_center", duration=3.0)
        entry = overlay.entries[0]
        assert entry.text == "Test"
        assert entry.position == "bottom_center"
        assert entry.start_time == 0.0
        assert entry.end_time == pytest.approx(3.0)


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------


class TestRendering:
    def test_render_on_frame_preserves_shape(self, overlay, frame):
        """Rendering text should not change frame dimensions."""
        overlay.add_title("Hello", position="center", duration=10.0)
        result = overlay.render_on_frame(frame, current_time=1.0)
        assert result.shape == frame.shape

    def test_render_on_frame_returns_uint8(self, overlay, frame):
        """Output dtype should remain uint8."""
        overlay.add_title("Hello", position="center", duration=10.0)
        result = overlay.render_on_frame(frame, current_time=1.0)
        assert result.dtype == np.uint8

    def test_render_without_active_entries(self, overlay, frame):
        """When no entries are active, the frame should be returned as-is."""
        overlay.add_title("Hello", position="center", start_time=5.0, duration=2.0)
        result = overlay.render_on_frame(frame, current_time=0.0)
        np.testing.assert_array_equal(result, frame)


# ---------------------------------------------------------------------------
# Clear
# ---------------------------------------------------------------------------


class TestClear:
    def test_clear_texts(self, overlay):
        """After clear, no text entries should remain."""
        overlay.add_title("Title 1", duration=5.0)
        overlay.add_title("Title 2", duration=5.0)
        assert len(overlay.entries) == 2

        overlay.clear()
        assert len(overlay.entries) == 0


# ---------------------------------------------------------------------------
# Position calculations
# ---------------------------------------------------------------------------


class TestPositionCalculations:
    def test_center_position_is_roughly_centered(self, overlay):
        """The center position should place text near the middle of the frame."""
        # Use a known text size to verify calculation
        text_size = (60, 20)  # text width, height
        frame_size = (300, 200)  # frame width, height
        padding = 10

        x, y = overlay._calculate_position("center", text_size, frame_size, padding)
        # Center: ((300-60)//2, (200-20)//2) = (120, 90)
        assert x == 120
        assert y == 90

    def test_top_left_position(self, overlay):
        """top_left should place text at (padding, padding)."""
        text_size = (50, 20)
        frame_size = (300, 200)
        padding = 10

        x, y = overlay._calculate_position("top_left", text_size, frame_size, padding)
        assert x == padding
        assert y == padding

    def test_bottom_right_position(self, overlay):
        """bottom_right should be anchored to the bottom-right corner."""
        text_size = (50, 20)
        frame_size = (300, 200)
        padding = 10

        x, y = overlay._calculate_position("bottom_right", text_size, frame_size, padding)
        assert x == 300 - 50 - 10  # frame_w - text_w - padding
        assert y == 200 - 20 - 10  # frame_h - text_h - padding
