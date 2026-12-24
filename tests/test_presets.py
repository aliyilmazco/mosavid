"""
Tests for config.presets
"""

import pytest

from mosavid.config.presets import (
    PRESETS,
    VideoPreset,
    get_preset,
    get_preset_for_duration,
    list_presets,
)
from mosavid.config.settings import ANIMATION_TYPES, PLACEMENT_ORDERS

# ---------------------------------------------------------------------------
# get_preset
# ---------------------------------------------------------------------------


class TestGetPreset:
    def test_valid_short(self):
        p = get_preset("short")
        assert p is not None
        assert isinstance(p, VideoPreset)
        assert p.name == "Short"

    def test_valid_standard(self):
        p = get_preset("standard")
        assert p is not None
        assert p.name == "Standard"

    def test_invalid_returns_none(self):
        assert get_preset("nonexistent_preset") is None

    def test_case_sensitivity(self):
        """Preset lookup is .lower() based, but keys are already lower."""
        p = get_preset("SHORT")
        # The function does .lower() so this should work
        assert p is not None

    def test_all_preset_keys_retrievable(self):
        for key in PRESETS:
            assert get_preset(key) is not None


# ---------------------------------------------------------------------------
# All presets validation
# ---------------------------------------------------------------------------


class TestAllPresetsValid:
    @pytest.mark.parametrize("name", list(PRESETS.keys()))
    def test_has_valid_resolution(self, name):
        p = PRESETS[name]
        w, h = p.resolution
        assert w > 0
        assert h > 0

    @pytest.mark.parametrize("name", list(PRESETS.keys()))
    def test_has_valid_fps(self, name):
        assert PRESETS[name].fps > 0

    @pytest.mark.parametrize("name", list(PRESETS.keys()))
    def test_has_valid_stride(self, name):
        assert PRESETS[name].stride > 0

    @pytest.mark.parametrize("name", list(PRESETS.keys()))
    def test_has_valid_tiles_per_second(self, name):
        assert PRESETS[name].tiles_per_second > 0

    @pytest.mark.parametrize("name", list(PRESETS.keys()))
    def test_animation_is_known(self, name):
        assert PRESETS[name].animation in ANIMATION_TYPES

    @pytest.mark.parametrize("name", list(PRESETS.keys()))
    def test_placement_order_is_known(self, name):
        assert PRESETS[name].placement_order in PLACEMENT_ORDERS

    @pytest.mark.parametrize("name", list(PRESETS.keys()))
    def test_duration_range_valid(self, name):
        p = PRESETS[name]
        assert p.min_duration > 0
        assert p.max_duration >= p.min_duration

    @pytest.mark.parametrize("name", list(PRESETS.keys()))
    def test_has_description(self, name):
        assert len(PRESETS[name].description) > 0

    @pytest.mark.parametrize("name", list(PRESETS.keys()))
    def test_volume_in_range(self, name):
        vol = PRESETS[name].background_music_volume
        assert 0.0 <= vol <= 1.0


# ---------------------------------------------------------------------------
# list_presets
# ---------------------------------------------------------------------------


class TestListPresets:
    def test_returns_dict(self):
        result = list_presets()
        assert isinstance(result, dict)

    def test_same_keys_as_presets(self):
        result = list_presets()
        assert set(result.keys()) == set(PRESETS.keys())

    def test_values_are_strings(self):
        for desc in list_presets().values():
            assert isinstance(desc, str)
            assert len(desc) > 0


# ---------------------------------------------------------------------------
# get_preset_for_duration
# ---------------------------------------------------------------------------


class TestGetPresetForDuration:
    def test_short_duration_finds_preset(self):
        """15 seconds should match short (15-60)."""
        p = get_preset_for_duration(15)
        assert p is not None
        assert isinstance(p, VideoPreset)
        assert p.min_duration <= 15 <= p.max_duration

    def test_standard_duration(self):
        """90 seconds should match standard (60-180)."""
        p = get_preset_for_duration(90)
        assert p.min_duration <= 90 <= p.max_duration

    def test_very_long_returns_fallback(self):
        """A very long duration that matches no preset should fall back to standard."""
        p = get_preset_for_duration(99999)
        assert p is not None
        assert isinstance(p, VideoPreset)
        assert p.name == "Standard"

    def test_returns_first_match(self):
        """The function returns the first preset whose range covers the duration."""
        p = get_preset_for_duration(30)
        assert p is not None
        assert p.min_duration <= 30 <= p.max_duration
