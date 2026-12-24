"""Tests for effects.text_overlay module."""

import contextlib

import numpy as np
import pytest
from PIL import ImageFont

from mosavid.effects import text_overlay
from mosavid.effects.text_overlay import TextOverlay, TextStyle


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


class TestTitleLayout:
    @staticmethod
    def drawn(text, size, width=1080):
        """Rows and columns that a white title changes on a black frame."""
        overlay = TextOverlay()
        overlay.add_title(text, "top_center", TextStyle(font_size=size, shadow=False))
        frame = overlay.render_on_frame(np.zeros((600, width, 3), dtype=np.uint8), 0.0)
        return np.flatnonzero(frame.any(axis=(1, 2))), np.flatnonzero(frame.any(axis=(0, 2)))

    @pytest.mark.parametrize("system_fonts", [True, False])
    def test_title_has_the_requested_size(self, monkeypatch, system_fonts):
        """Without a system font the title used to be 10 pixels high."""
        if not system_fonts:
            monkeypatch.setattr(text_overlay, "SYSTEM_FONTS", ())
        text_overlay.load_font.cache_clear()
        rows, _ = self.drawn("Hg", 96)
        text_overlay.load_font.cache_clear()
        assert 70 <= rows[-1] - rows[0] <= 110

    def test_long_title_is_wrapped_inside_the_frame(self):
        rows, columns = self.drawn("A title that is much too long for one line of a video", 80)
        assert columns[0] > 0
        assert columns[-1] < 1079
        assert rows[-1] - rows[0] > 100  # Two lines

    def test_short_title_stays_on_one_line(self):
        rows, _ = self.drawn("Hello", 80)
        assert rows[-1] - rows[0] < 80

    def test_long_title_without_spaces_is_wrapped(self):
        rows, columns = self.drawn("mosavid" * 15, 80)
        assert columns[0] > 0
        assert columns[-1] < 1079
        assert rows[-1] - rows[0] > 160  # Three lines

    @pytest.mark.parametrize("text", ["Çığ", "Привет", "蒙娜丽莎", "モナ・リザ", "모나리자"])
    def test_font_has_the_letters_of_the_title(self, text):
        """Chinese, Japanese and Korean titles used to be rows of empty boxes."""
        installed = []
        for name in text_overlay.SYSTEM_FONTS:
            with contextlib.suppress(OSError):
                installed.append(ImageFont.truetype(name, 40))
        if all(text_overlay.missing_letters(font, text) for font in installed):
            pytest.skip("No installed font has these letters")
        assert text_overlay.missing_letters(text_overlay.load_font(None, 40, text), text) == 0
