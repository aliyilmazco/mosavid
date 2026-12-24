"""
Tests for config.settings
"""

import pytest

from mosavid.config.settings import (
    ANIMATION_TYPES,
    DEFAULT_SETTINGS,
    PLACEMENT_ORDERS,
    RESOLUTIONS,
    Settings,
    get_resolution,
    validate_stride,
)

# ---------------------------------------------------------------------------
# get_resolution
# ---------------------------------------------------------------------------


class TestGetResolution:
    def test_1080p(self):
        assert get_resolution("1080p") == (1920, 1080)

    def test_720p(self):
        assert get_resolution("720p") == (1280, 720)

    def test_4k(self):
        assert get_resolution("4k") == (3840, 2160)

    def test_shorts(self):
        assert get_resolution("shorts") == (1080, 1920)

    def test_case_insensitive(self):
        assert get_resolution("1080P") == (1920, 1080)
        assert get_resolution("4K") == (3840, 2160)

    def test_invalid_returns_default_1080p(self):
        result = get_resolution("nonexistent_resolution")
        assert result == (1920, 1080)

    def test_empty_string_returns_default(self):
        result = get_resolution("")
        assert result == (1920, 1080)


class TestAllResolutionsPositive:
    @pytest.mark.parametrize("name", list(RESOLUTIONS.keys()))
    def test_dimensions_non_negative(self, name):
        """All preset resolutions should have non-negative width and height."""
        w, h = RESOLUTIONS[name]
        assert w >= 0
        assert h >= 0

    def test_non_auto_resolutions_positive(self):
        """Every resolution except 'auto' should have strictly positive dimensions."""
        for name, (w, h) in RESOLUTIONS.items():
            if name != "auto":
                assert w > 0, f"{name} width should be positive"
                assert h > 0, f"{name} height should be positive"


# ---------------------------------------------------------------------------
# validate_stride
# ---------------------------------------------------------------------------


class TestValidateStride:
    def test_valid_stride_unchanged(self):
        assert validate_stride(10, 200, 200) == 10

    def test_too_small_clamped(self):
        result = validate_stride(2, 200, 200)
        assert result == 5  # min_stride

    def test_too_large_clamped(self):
        result = validate_stride(100, 200, 200)
        assert result == 20  # min(200, 200) // 10

    def test_boundary_min(self):
        assert validate_stride(5, 200, 200) == 5

    def test_boundary_max(self):
        assert validate_stride(20, 200, 200) == 20


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------


class TestConstants:
    def test_animation_types_contains_expected(self):
        assert "none" in ANIMATION_TYPES
        assert "drop_in" in ANIMATION_TYPES
        assert "fade_in" in ANIMATION_TYPES

    def test_placement_orders_contains_expected(self):
        assert "row_by_row" in PLACEMENT_ORDERS
        assert "random" in PLACEMENT_ORDERS
        assert "spiral" in PLACEMENT_ORDERS

    def test_animation_types_count(self):
        assert len(ANIMATION_TYPES) == 7

    def test_placement_orders_count(self):
        assert len(PLACEMENT_ORDERS) == 6


# ---------------------------------------------------------------------------
# Settings dataclass
# ---------------------------------------------------------------------------


class TestSettingsDataclass:
    def test_default_settings_exist(self):
        assert DEFAULT_SETTINGS is not None

    def test_default_resolution(self):
        assert DEFAULT_SETTINGS.default_resolution == (1920, 1080)

    def test_default_fps(self):
        assert DEFAULT_SETTINGS.default_fps == 30

    def test_default_stride(self):
        assert DEFAULT_SETTINGS.default_stride == 10

    def test_custom_settings(self):
        s = Settings(default_fps=60, default_stride=20)
        assert s.default_fps == 60
        assert s.default_stride == 20
