"""
Tests for core.aspect_ratio_handler.AspectRatioHandler
"""

import numpy as np
import pytest

from mosavid.core.aspect_ratio_handler import AspectRatioConfig, AspectRatioHandler

# ---------------------------------------------------------------------------
# Canvas size calculations
# ---------------------------------------------------------------------------


class TestCalculateCanvasSize:
    def test_16_9_canvas_size(self):
        """A square image with 16:9 target should produce a wider canvas."""
        config = AspectRatioConfig(target_ratio=(16, 9))
        handler = AspectRatioHandler(config)

        canvas_w, canvas_h, scaled_w, scaled_h, off_x, off_y = handler.calculate_canvas_size(
            image_width=100, image_height=100, stride=10
        )

        # Canvas should be wider than tall for 16:9
        assert canvas_w > canvas_h
        # Aspect ratio should be close to 16/9
        assert abs(canvas_w / canvas_h - 16 / 9) < 0.2

    def test_9_16_canvas_size(self):
        """Vertical 9:16 ratio should produce a taller canvas."""
        config = AspectRatioConfig(target_ratio=(9, 16))
        handler = AspectRatioHandler(config)

        canvas_w, canvas_h, scaled_w, scaled_h, off_x, off_y = handler.calculate_canvas_size(
            image_width=100, image_height=100, stride=10
        )

        assert canvas_h > canvas_w
        assert abs(canvas_w / canvas_h - 9 / 16) < 0.1

    def test_1_1_canvas_size(self):
        """1:1 ratio on a non-square image should produce a square canvas."""
        config = AspectRatioConfig(target_ratio=(1, 1))
        handler = AspectRatioHandler(config)

        canvas_w, canvas_h, _, _, _, _ = handler.calculate_canvas_size(
            image_width=200, image_height=100, stride=10
        )

        assert canvas_w == canvas_h


class TestStrideAlignment:
    @pytest.mark.parametrize("ratio", [(16, 9), (9, 16), (1, 1), (4, 3)])
    def test_all_dimensions_multiple_of_stride(self, ratio):
        """All returned dimensions and offsets must be multiples of stride."""
        stride = 10
        config = AspectRatioConfig(target_ratio=ratio)
        handler = AspectRatioHandler(config)

        canvas_w, canvas_h, scaled_w, scaled_h, off_x, off_y = handler.calculate_canvas_size(
            image_width=137, image_height=89, stride=stride
        )

        assert canvas_w % stride == 0, f"canvas_w={canvas_w} not aligned"
        assert canvas_h % stride == 0, f"canvas_h={canvas_h} not aligned"
        assert scaled_w % stride == 0, f"scaled_w={scaled_w} not aligned"
        assert scaled_h % stride == 0, f"scaled_h={scaled_h} not aligned"
        assert off_x % stride == 0, f"off_x={off_x} not aligned"
        assert off_y % stride == 0, f"off_y={off_y} not aligned"

    def test_custom_stride(self):
        config = AspectRatioConfig(target_ratio=(16, 9))
        handler = AspectRatioHandler(config)

        stride = 15
        canvas_w, canvas_h, scaled_w, scaled_h, off_x, off_y = handler.calculate_canvas_size(
            image_width=200, image_height=150, stride=stride
        )

        assert canvas_w % stride == 0
        assert canvas_h % stride == 0
        assert scaled_w % stride == 0
        assert scaled_h % stride == 0


# ---------------------------------------------------------------------------
# Zero dimension validation
# ---------------------------------------------------------------------------


class TestZeroDimensionValidation:
    def test_zero_width_raises(self):
        config = AspectRatioConfig(target_ratio=(16, 9))
        handler = AspectRatioHandler(config)
        with pytest.raises(ValueError, match="positive"):
            handler.calculate_canvas_size(image_width=0, image_height=100, stride=10)

    def test_zero_height_raises(self):
        config = AspectRatioConfig(target_ratio=(16, 9))
        handler = AspectRatioHandler(config)
        with pytest.raises(ValueError, match="positive"):
            handler.calculate_canvas_size(image_width=100, image_height=0, stride=10)


# ---------------------------------------------------------------------------
# apply_aspect_ratio
# ---------------------------------------------------------------------------


class TestApplyAspectRatio:
    def test_output_shape_matches_canvas(self):
        """Output image dimensions should match the calculated canvas size."""
        config = AspectRatioConfig(target_ratio=(16, 9))
        handler = AspectRatioHandler(config)

        img = np.zeros((100, 100, 3), dtype=np.uint8)
        result = handler.apply_aspect_ratio(img, stride=10)

        canvas_w, canvas_h, _, _, _, _ = handler.calculate_canvas_size(100, 100, 10)
        assert result.shape[0] == canvas_h
        assert result.shape[1] == canvas_w
        assert result.shape[2] == 3

    def test_output_has_three_channels(self):
        config = AspectRatioConfig(target_ratio=(16, 9))
        handler = AspectRatioHandler(config)

        img = np.zeros((80, 120, 3), dtype=np.uint8)
        result = handler.apply_aspect_ratio(img, stride=10)

        assert result.ndim == 3
        assert result.shape[2] == 3


# ---------------------------------------------------------------------------
# Fill modes
# ---------------------------------------------------------------------------


class TestFillModes:
    @pytest.mark.parametrize("fill_mode", ["edge_extend", "blur", "color"])
    def test_fill_mode_produces_correct_shape(self, fill_mode):
        """Every fill mode should produce the same canvas dimensions."""
        config = AspectRatioConfig(target_ratio=(16, 9), fill_mode=fill_mode)
        handler = AspectRatioHandler(config)

        img = np.full((100, 100, 3), 128, dtype=np.uint8)
        result = handler.apply_aspect_ratio(img, stride=10)

        canvas_w, canvas_h, _, _, _, _ = handler.calculate_canvas_size(100, 100, 10)
        assert result.shape == (canvas_h, canvas_w, 3)

    def test_color_fill_uses_fill_color(self):
        """The color fill mode should paint empty areas with the configured color."""
        fill_color = (50, 100, 150)
        config = AspectRatioConfig(
            target_ratio=(16, 9),
            fill_mode="color",
            fill_color=fill_color,
        )
        handler = AspectRatioHandler(config)

        # Very small image to ensure large fill areas exist
        img = np.zeros((10, 10, 3), dtype=np.uint8)
        result = handler.apply_aspect_ratio(img, stride=10)

        # The top-left corner (0,0) should be the fill color if there is an offset
        canvas_w, canvas_h, _, _, off_x, off_y = handler.calculate_canvas_size(10, 10, 10)
        if off_x > 0:
            assert tuple(result[off_y, 0]) == fill_color
        if off_y > 0:
            assert tuple(result[0, off_x]) == fill_color

    def test_edge_extend_not_all_black(self):
        """Edge extend on a non-black image should not leave black fill areas."""
        config = AspectRatioConfig(target_ratio=(16, 9), fill_mode="edge_extend")
        handler = AspectRatioHandler(config)

        img = np.full((100, 100, 3), 200, dtype=np.uint8)
        result = handler.apply_aspect_ratio(img, stride=10)

        # The canvas should have no pure-black pixels if the source is non-black
        # Check a border pixel
        canvas_w, canvas_h, _, _, off_x, off_y = handler.calculate_canvas_size(100, 100, 10)
        if off_x > 0:
            pixel = result[canvas_h // 2, 0]
            assert not np.array_equal(pixel, [0, 0, 0])


# ---------------------------------------------------------------------------
# get_image_bounds
# ---------------------------------------------------------------------------


class TestGetImageBounds:
    def test_bounds_inside_canvas(self):
        config = AspectRatioConfig(target_ratio=(16, 9))
        handler = AspectRatioHandler(config)

        x1, y1, x2, y2 = handler.get_image_bounds(100, 100, stride=10)
        canvas_w, canvas_h, _, _, _, _ = handler.calculate_canvas_size(100, 100, 10)

        assert x1 >= 0
        assert y1 >= 0
        assert x2 <= canvas_w
        assert y2 <= canvas_h
        assert x2 > x1
        assert y2 > y1
