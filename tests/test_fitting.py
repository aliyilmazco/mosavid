"""Tests for core.fitting: nothing may get distorted."""

import numpy as np
import pytest

from mosavid.core.fitting import BACKGROUND, content_box, crop_to_aspect, fit_frame


class TestFitFrame:
    @pytest.mark.parametrize("target", [(1080, 1920), (1920, 1080), (1080, 1080), (640, 360)])
    @pytest.mark.parametrize("source", [(400, 300), (300, 400), (200, 200), (1000, 100)])
    def test_keeps_the_aspect_ratio(self, source, target):
        _, _, width, height = content_box(*source, *target)
        assert width / height == pytest.approx(source[0] / source[1], rel=0.02)
        assert width == target[0] or height == target[1]

    def test_adds_bars(self):
        frame = np.full((300, 400, 3), 200, dtype=np.uint8)
        result = fit_frame(frame, 90, 160)
        assert result.shape == (160, 90, 3)
        assert tuple(result[0, 0]) == BACKGROUND
        assert tuple(result[80, 45]) == (200, 200, 200)

    def test_same_size_is_untouched(self):
        frame = np.zeros((10, 20, 3), dtype=np.uint8)
        assert fit_frame(frame, 20, 10) is frame

    def test_odd_edge_pixel_is_dropped_without_scaling(self):
        frame = np.random.default_rng(1).integers(0, 255, (45, 75, 3), dtype=np.uint8)
        np.testing.assert_array_equal(fit_frame(frame, 74, 44), frame[:44, :74])


class TestCropToAspect:
    @pytest.mark.parametrize("target", [(1080, 1920), (1920, 1080), (1080, 1080)])
    @pytest.mark.parametrize("source", [(1365, 1023), (600, 900), (640, 640)])
    @pytest.mark.parametrize("stride", [8, 15])
    def test_fills_the_video(self, source, target, stride):
        result = crop_to_aspect(np.zeros((source[1], source[0], 3), np.uint8), *target, stride)
        height, width = result.shape[:2]
        assert width % stride == 0
        assert height % stride == 0
        assert content_box(width, height, *target)[2:] == target

    def test_keeps_the_center(self):
        image = np.zeros((100, 300, 3), dtype=np.uint8)
        image[:, 100:200] = 255
        result = crop_to_aspect(image, 100, 100, 10)
        assert result.shape == (100, 100, 3)
        assert result.min() == 255

    def test_image_smaller_than_a_tile(self):
        assert crop_to_aspect(np.zeros((3, 3, 3), np.uint8), 9, 16, 10).size > 0
