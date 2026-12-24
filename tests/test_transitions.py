"""Tests for effects.transitions module."""

import numpy as np
import pytest

from mosavid.effects.transitions import TransitionEffect, TransitionType, create_split_view


@pytest.fixture
def frame_from():
    """A solid blue 100x100 frame (BGR)."""
    return np.full((100, 100, 3), (255, 0, 0), dtype=np.uint8)


@pytest.fixture
def frame_to():
    """A solid red 100x100 frame (BGR)."""
    return np.full((100, 100, 3), (0, 0, 255), dtype=np.uint8)


# ---------------------------------------------------------------------------
# Fade transition
# ---------------------------------------------------------------------------


class TestFadeTransition:
    def test_fade_at_zero(self, frame_from, frame_to):
        """progress=0 should return the source frame unchanged."""
        effect = TransitionEffect(TransitionType.FADE, duration_frames=30)
        result = effect.apply(frame_from, frame_to, progress=0.0)
        np.testing.assert_array_equal(result, frame_from)

    def test_fade_at_one(self, frame_from, frame_to):
        """progress=1 should return the destination frame."""
        effect = TransitionEffect(TransitionType.FADE, duration_frames=30)
        result = effect.apply(frame_from, frame_to, progress=1.0)
        np.testing.assert_array_equal(result, frame_to)

    def test_fade_midpoint(self, frame_from, frame_to):
        """progress=0.5 should produce a blend of both frames."""
        effect = TransitionEffect(TransitionType.FADE, duration_frames=30)
        result = effect.apply(frame_from, frame_to, progress=0.5)
        # The result should be different from both input frames
        assert not np.array_equal(result, frame_from)
        assert not np.array_equal(result, frame_to)
        # At 0.5 blend, each channel should be roughly the average
        # Blue channel of frame_from is 255, frame_to is 0 -> ~127
        assert 120 <= result[50, 50, 0] <= 135


# ---------------------------------------------------------------------------
# Wipe transition
# ---------------------------------------------------------------------------


class TestWipeTransition:
    def test_wipe_left(self, frame_from, frame_to):
        """Wipe left at 50% should have frame_to on the left half."""
        effect = TransitionEffect(TransitionType.WIPE_LEFT, duration_frames=30)
        result = effect.apply(frame_from, frame_to, progress=0.5)

        boundary = 50  # 100 * 0.5
        # Left side should be frame_to
        np.testing.assert_array_equal(result[:, :boundary], frame_to[:, :boundary])
        # Right side should be frame_from
        np.testing.assert_array_equal(result[:, boundary:], frame_from[:, boundary:])


# ---------------------------------------------------------------------------
# Split view
# ---------------------------------------------------------------------------


class TestSplitView:
    def test_split_view_half(self, frame_from, frame_to):
        """Split at 0.5 should contain pixels from both images."""
        result = create_split_view(frame_from, frame_to, split_position=0.5)
        # Left half should match frame_from (original)
        np.testing.assert_array_equal(result[:, :48], frame_from[:, :48])
        # Right half should match frame_to (mosaic), skip boundary line
        np.testing.assert_array_equal(result[:, 52:], frame_to[:, 52:])

    def test_split_view_shape(self, frame_from, frame_to):
        """Output shape should match input shape."""
        result = create_split_view(frame_from, frame_to, split_position=0.5)
        assert result.shape == frame_from.shape


# ---------------------------------------------------------------------------
# All transition types should not crash
# ---------------------------------------------------------------------------


class TestAllTransitionTypes:
    @pytest.mark.parametrize("transition_type", list(TransitionType))
    def test_transition_does_not_crash(self, frame_from, frame_to, transition_type):
        """Every transition type should run without error."""
        effect = TransitionEffect(transition_type, duration_frames=30)
        result = effect.apply(frame_from, frame_to, progress=0.5)
        assert result.shape == frame_from.shape
        assert result.dtype == np.uint8
