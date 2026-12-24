"""Tests for audio.sound_effects module."""

import numpy as np
import pytest

from mosavid.audio.sound_effects import SoundEffectManager


@pytest.fixture
def manager():
    """A SoundEffectManager with no sounds directory."""
    return SoundEffectManager(sounds_directory=None)


# ---------------------------------------------------------------------------
# create_click_sound
# ---------------------------------------------------------------------------


class TestCreateClickSound:
    def test_create_click_sound_shape(self, manager):
        """Click sound should return an int16 numpy array."""
        audio = manager.create_click_sound()
        assert isinstance(audio, np.ndarray)
        assert audio.dtype == np.int16

    def test_create_click_sound_not_empty(self, manager):
        """Click sound should contain non-zero values."""
        audio = manager.create_click_sound()
        assert len(audio) > 0
        assert np.any(audio != 0)

    def test_create_click_sound_length(self, manager):
        """50ms at 44100Hz should produce ~2205 samples."""
        audio = manager.create_click_sound(frequency=800, duration_ms=50, sample_rate=44100)
        expected_samples = int(44100 * 0.05)
        assert len(audio) == expected_samples

    def test_create_click_sound_custom_frequency(self, manager):
        """Different frequencies should produce different waveforms."""
        low = manager.create_click_sound(frequency=200)
        high = manager.create_click_sound(frequency=2000)
        assert not np.array_equal(low, high)


# ---------------------------------------------------------------------------
# create_pop_sound
# ---------------------------------------------------------------------------


class TestCreatePopSound:
    def test_create_pop_sound_shape(self, manager):
        """Pop sound should return an int16 numpy array."""
        audio = manager.create_pop_sound()
        assert isinstance(audio, np.ndarray)
        assert audio.dtype == np.int16

    def test_create_pop_sound_not_empty(self, manager):
        """Pop sound should contain non-zero values."""
        audio = manager.create_pop_sound()
        assert len(audio) > 0
        assert np.any(audio != 0)

    def test_create_pop_sound_length(self, manager):
        """0.1s at 44100Hz should produce ~4410 samples."""
        audio = manager.create_pop_sound(sample_rate=44100)
        expected_samples = int(44100 * 0.1)
        assert len(audio) == expected_samples


# ---------------------------------------------------------------------------
# Edge cases
# ---------------------------------------------------------------------------


class TestEdgeCases:
    def test_zero_duration_returns_empty(self, manager):
        """Zero duration should return an empty int16 array."""
        result = manager.create_click_sound(duration_ms=0)
        assert result.dtype == np.int16
        assert len(result) == 0

    def test_no_sounds_directory(self, manager):
        """Manager without a sounds directory should have no sound files."""
        assert not manager.has_sounds
        assert manager.get_placement_sound() is None
        assert manager.get_random_sound() is None

    def test_save_generated_sound(self, manager, tmp_path):
        """Saving a generated click sound should create a valid .wav file."""
        audio = manager.create_click_sound()
        output = str(tmp_path / "click.wav")
        result = manager.save_generated_sound(audio, output)
        assert result == output
        import os

        assert os.path.exists(output)
        assert os.path.getsize(output) > 0
