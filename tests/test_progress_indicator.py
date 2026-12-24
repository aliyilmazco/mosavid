"""Tests for effects.progress_indicator module."""

import numpy as np
import pytest

from mosavid.effects.progress_indicator import ProgressIndicator, ProgressStyle


@pytest.fixture
def indicator():
    """A ProgressIndicator with 100 total tiles."""
    return ProgressIndicator(total_tiles=100)


@pytest.fixture
def frame():
    """A 200x300 BGR frame (height=200, width=300)."""
    return np.zeros((200, 300, 3), dtype=np.uint8)


# ---------------------------------------------------------------------------
# Progress percentage
# ---------------------------------------------------------------------------


class TestProgressPercentage:
    def test_zero_tiles_returns_zero_progress(self):
        """When total_tiles is 0, progress should be 0.0."""
        ind = ProgressIndicator(total_tiles=0)
        assert ind.get_progress_percentage(0) == 0.0

    def test_progress_percentage_at_100(self, indicator):
        """When current_tile equals total_tiles, progress should be 100%."""
        assert indicator.get_progress_percentage(100) == pytest.approx(100.0)

    def test_progress_percentage_at_half(self, indicator):
        """50 out of 100 tiles should be 50%."""
        assert indicator.get_progress_percentage(50) == pytest.approx(50.0)


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------


class TestRendering:
    def test_render_on_frame_preserves_shape(self, indicator, frame):
        """Rendering the progress bar should not change frame dimensions."""
        result = indicator.render_on_frame(frame, current_tile=50)
        assert result.shape == frame.shape

    def test_render_on_frame_returns_uint8(self, indicator, frame):
        """Output dtype should remain uint8."""
        result = indicator.render_on_frame(frame, current_tile=50)
        assert result.dtype == np.uint8


# ---------------------------------------------------------------------------
# Themes
# ---------------------------------------------------------------------------


class TestThemes:
    def test_all_themes_load(self):
        """There should be 6 predefined themes."""
        assert len(ProgressIndicator.THEMES) == 6

    @pytest.mark.parametrize("theme", ["modern", "neon", "ocean", "minimal", "fire", "glass"])
    def test_theme_creates_indicator(self, theme):
        """Each theme should initialize without error."""
        style = ProgressStyle(theme=theme)
        ind = ProgressIndicator(total_tiles=100, style=style)
        assert ind.gradient_start == ProgressIndicator.THEMES[theme]["gradient_start"]
        assert ind.gradient_end == ProgressIndicator.THEMES[theme]["gradient_end"]


def test_statistics_use_video_time(indicator):
    """10 tiles per second of video, no matter how fast the rendering is."""
    for frame in range(31):
        elapsed, eta, speed = indicator._get_time_stats(frame // 3, frame / 30)
    assert elapsed == pytest.approx(1.0)
    assert speed == pytest.approx(10, rel=0.1)
    assert eta == pytest.approx((indicator.total_tiles - 10) / speed)
