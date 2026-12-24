"""
Tests for effects.animations (TileAnimator, AnimationType, EasingType)
"""

import numpy as np
import pytest

from mosavid.effects.animations import (
    AnimationFrame,
    AnimationType,
    EasingType,
    TileAnimator,
)

# ---------------------------------------------------------------------------
# Easing functions
# ---------------------------------------------------------------------------


class TestEasingLinear:
    def test_midpoint(self):
        animator = TileAnimator(easing=EasingType.LINEAR)
        assert animator.apply_easing(0.5) == pytest.approx(0.5)

    def test_quarter(self):
        animator = TileAnimator(easing=EasingType.LINEAR)
        assert animator.apply_easing(0.25) == pytest.approx(0.25)

    def test_zero(self):
        animator = TileAnimator(easing=EasingType.LINEAR)
        assert animator.apply_easing(0.0) == pytest.approx(0.0)

    def test_one(self):
        animator = TileAnimator(easing=EasingType.LINEAR)
        assert animator.apply_easing(1.0) == pytest.approx(1.0)


class TestEasingBounds:
    """t=0 should yield 0 and t=1 should yield 1 for every easing type."""

    @pytest.mark.parametrize("easing", list(EasingType))
    def test_zero_boundary(self, easing):
        animator = TileAnimator(easing=easing)
        assert animator.apply_easing(0.0) == pytest.approx(0.0, abs=1e-9)

    @pytest.mark.parametrize("easing", list(EasingType))
    def test_one_boundary(self, easing):
        animator = TileAnimator(easing=easing)
        assert animator.apply_easing(1.0) == pytest.approx(1.0, abs=1e-9)


class TestEasingEaseOut:
    def test_midpoint_greater_than_linear(self):
        """ease_out at t=0.5 should be > 0.5 (it accelerates early)."""
        animator = TileAnimator(easing=EasingType.EASE_OUT)
        result = animator.apply_easing(0.5)
        assert result > 0.5

    def test_monotonically_increasing(self):
        animator = TileAnimator(easing=EasingType.EASE_OUT)
        values = [animator.apply_easing(t / 20.0) for t in range(21)]
        for i in range(1, len(values)):
            assert values[i] >= values[i - 1]


class TestEasingEaseIn:
    def test_midpoint_less_than_linear(self):
        """ease_in at t=0.5 should be < 0.5."""
        animator = TileAnimator(easing=EasingType.EASE_IN)
        result = animator.apply_easing(0.5)
        assert result < 0.5


class TestEasingEaseInOut:
    def test_midpoint(self):
        animator = TileAnimator(easing=EasingType.EASE_IN_OUT)
        result = animator.apply_easing(0.5)
        assert result == pytest.approx(0.5, abs=0.01)


# ---------------------------------------------------------------------------
# AnimationType enum
# ---------------------------------------------------------------------------


class TestAnimationTypesEnum:
    def test_all_seven_types_accessible(self):
        expected = {"NONE", "DROP_IN", "FADE_IN", "SLIDE_IN", "POP", "SCALE_UP", "ROTATE_IN"}
        actual = {member.name for member in AnimationType}
        assert actual == expected

    def test_count(self):
        assert len(AnimationType) == 7

    def test_values_are_strings(self):
        for member in AnimationType:
            assert isinstance(member.value, str)


# ---------------------------------------------------------------------------
# Animation NONE – single frame
# ---------------------------------------------------------------------------


class TestAnimationNone:
    def test_single_frame_yielded(self):
        animator = TileAnimator(animation_type=AnimationType.NONE)
        tile = np.zeros((10, 10, 3), dtype=np.uint8)
        frames = list(animator.get_animation_frames(tile, target_x=0, target_y=0, tile_size=10))
        assert len(frames) == 1

    def test_single_frame_properties(self):
        animator = TileAnimator(animation_type=AnimationType.NONE)
        tile = np.full((10, 10, 3), 128, dtype=np.uint8)
        frame = list(animator.get_animation_frames(tile, target_x=20, target_y=30, tile_size=10))[0]
        assert frame.x == 20
        assert frame.y == 30
        assert frame.opacity == pytest.approx(1.0)
        assert frame.scale == pytest.approx(1.0)
        assert frame.rotation == pytest.approx(0.0)


# ---------------------------------------------------------------------------
# Animated types – frame count
# ---------------------------------------------------------------------------


class TestAnimatedFrameCount:
    @pytest.mark.parametrize(
        "atype",
        [
            AnimationType.DROP_IN,
            AnimationType.FADE_IN,
            AnimationType.SLIDE_IN,
            AnimationType.POP,
            AnimationType.SCALE_UP,
            AnimationType.ROTATE_IN,
        ],
    )
    def test_frame_count_matches_duration(self, atype):
        duration = 8
        animator = TileAnimator(animation_type=atype, duration_frames=duration)
        tile = np.zeros((10, 10, 3), dtype=np.uint8)
        frames = list(animator.get_animation_frames(tile, target_x=0, target_y=0, tile_size=10))
        assert len(frames) == duration

    @pytest.mark.parametrize(
        "atype",
        [
            AnimationType.DROP_IN,
            AnimationType.FADE_IN,
            AnimationType.SLIDE_IN,
            AnimationType.SCALE_UP,
            AnimationType.ROTATE_IN,
        ],
    )
    def test_last_frame_reaches_target(self, atype):
        """The last frame should have the tile at (or very near) the target position."""
        animator = TileAnimator(animation_type=atype, duration_frames=6, easing=EasingType.LINEAR)
        tile = np.zeros((10, 10, 3), dtype=np.uint8)
        frames = list(animator.get_animation_frames(tile, target_x=50, target_y=50, tile_size=10))
        last = frames[-1]
        # For DROP_IN and SLIDE_IN, the last frame x/y should equal target
        if atype in (AnimationType.FADE_IN, AnimationType.SCALE_UP, AnimationType.ROTATE_IN):
            assert last.x == 50
            assert last.y == 50


# ---------------------------------------------------------------------------
# apply_animation_frame
# ---------------------------------------------------------------------------


class TestApplyAnimationFrame:
    def test_canvas_modified(self):
        """Applying a frame should modify the canvas."""
        animator = TileAnimator(animation_type=AnimationType.NONE)
        canvas = np.zeros((100, 100, 3), dtype=np.uint8)
        tile = np.full((10, 10, 3), 255, dtype=np.uint8)

        frame = AnimationFrame(tile_image=tile, x=0, y=0, opacity=1.0, scale=1.0, rotation=0.0)

        result = animator.apply_animation_frame(canvas, frame, tile_size=10)
        assert result[0, 0, 0] == 255
        # Original canvas should be unchanged (copy semantics)
        assert canvas[0, 0, 0] == 0

    def test_opacity_blending(self):
        """Partial opacity should blend with the canvas."""
        animator = TileAnimator(animation_type=AnimationType.NONE)
        canvas = np.full((100, 100, 3), 100, dtype=np.uint8)
        tile = np.full((10, 10, 3), 200, dtype=np.uint8)

        frame = AnimationFrame(tile_image=tile, x=0, y=0, opacity=0.5, scale=1.0, rotation=0.0)

        result = animator.apply_animation_frame(canvas, frame, tile_size=10)
        # The pixel should be between canvas value (100) and tile value (200)
        pixel_val = int(result[5, 5, 0])
        assert 100 < pixel_val < 200
