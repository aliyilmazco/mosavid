"""
Sound Effects - Sound effects management
"""

import glob
import logging
import os
import random
from dataclasses import dataclass
from typing import Optional

import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class SoundEvent:
    """Sound event."""

    time: float
    sound_path: str
    volume: float = 1.0


class SoundEffectManager:
    """Tile placement sound effects."""

    def __init__(self, sounds_directory: Optional[str] = None):
        """
        Args:
            sounds_directory: Sound effects directory
        """
        self.sounds_directory = sounds_directory
        self._sound_files: list[str] = []
        self._load_sounds()

    def _load_sounds(self) -> None:
        """Load sound files."""
        if self.sounds_directory and os.path.exists(self.sounds_directory):
            patterns = ["*.mp3", "*.wav", "*.ogg", "*.m4a"]
            for pattern in patterns:
                self._sound_files.extend(glob.glob(os.path.join(self.sounds_directory, pattern)))

    def get_placement_sound(self, variation: int = 0) -> Optional[str]:
        """
        Get tile placement sound effect.

        Args:
            variation: Variation number

        Returns:
            Sound file path or None
        """
        if not self._sound_files:
            return None

        idx = variation % len(self._sound_files)
        return self._sound_files[idx]

    def get_random_sound(self) -> Optional[str]:
        """Get random sound effect."""
        if not self._sound_files:
            return None
        return random.choice(self._sound_files)

    def generate_placement_sounds(
        self, total_tiles: int, duration: float, fps: int = 30, sound_interval: int = 1
    ) -> list[SoundEvent]:
        """
        Generate sound events for tile placements.

        Args:
            total_tiles: Total number of tiles
            duration: Video duration
            fps: Video FPS
            sound_interval: Play sound every N tiles

        Returns:
            List of sound events
        """
        events = []
        time_per_tile = duration / total_tiles

        for i in range(0, total_tiles, sound_interval):
            time = i * time_per_tile
            sound = self.get_placement_sound(i)

            if sound:
                # Slight volume variation
                volume = 0.7 + random.random() * 0.3

                events.append(SoundEvent(time=time, sound_path=sound, volume=volume))

        return events

    def create_click_sound(
        self, frequency: int = 800, duration_ms: int = 50, sample_rate: int = 44100
    ) -> np.ndarray:
        """
        Create programmatic click sound.

        Args:
            frequency: Frequency (Hz)
            duration_ms: Duration (milliseconds)
            sample_rate: Sample rate

        Returns:
            Audio data (numpy array)
        """
        duration = duration_ms / 1000.0
        if duration <= 0:
            return np.zeros(0, dtype=np.int16)
        t = np.linspace(0, duration, int(sample_rate * duration), False)

        # Sine wave
        wave = np.sin(2 * np.pi * frequency * t)

        # Envelope (fast attack, fast decay)
        envelope = np.exp(-t * 50)

        # Combine and normalize
        audio = wave * envelope
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            audio = audio / max_val

        return (audio * 32767).astype(np.int16)

    def create_pop_sound(self, sample_rate: int = 44100) -> np.ndarray:
        """
        Create pop/bubble sound.

        Returns:
            Audio data
        """
        duration = 0.1
        t = np.linspace(0, duration, int(sample_rate * duration), False)

        # Frequency sweep (high to low)
        freq_start = 1000
        freq_end = 300
        freq = np.linspace(freq_start, freq_end, len(t))

        wave = np.sin(2 * np.pi * freq * t)

        # Envelope
        envelope = np.exp(-t * 30)

        audio = wave * envelope
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            audio = audio / max_val

        return (audio * 32767).astype(np.int16)

    def save_generated_sound(
        self, audio_data: np.ndarray, output_path: str, sample_rate: int = 44100
    ) -> str:
        """
        Save generated sound to file.

        Args:
            audio_data: Audio data
            output_path: Output file path
            sample_rate: Sample rate

        Returns:
            File path
        """
        try:
            import wave

            with wave.open(output_path, "w") as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(sample_rate)
                wav_file.writeframes(audio_data.tobytes())
            return output_path
        except Exception as e:
            logger.warning(f"Failed to save audio file: {e}")
            return ""

    @property
    def has_sounds(self) -> bool:
        """Are there any sound files?"""
        return len(self._sound_files) > 0
