"""
Audio Manager - Background music and sound effects
"""

from __future__ import annotations

import os
import tempfile
import wave

import numpy as np

from mosavid.media import SAMPLE_RATE, MediaError, add_audio, decode_audio


class AudioManager:
    """Collects the music and sound effects of a video and mixes them into it."""

    def __init__(self, music_path: str | None = None):
        """
        Args:
            music_path: Background music file path
        """
        self.music_path = None
        self.volume = 0.5
        self.fade_in = 2.0
        self.fade_out = 2.0
        self._sound_events: list[tuple[float, str | np.ndarray, float]] = []

        if music_path:
            self.set_background_music(music_path)

    def set_background_music(
        self, music_path: str, volume: float = 0.5, fade_in: float = 2.0, fade_out: float = 2.0
    ) -> None:
        """
        Set background music. It is looped or trimmed to the video length.

        Args:
            music_path: Music file path
            volume: Volume level (0.0 - 1.0)
            fade_in: Fade-in duration (seconds)
            fade_out: Fade-out duration (seconds)
        """
        if not os.path.exists(music_path):
            raise FileNotFoundError(f"Music file not found: {music_path}")
        # Find out now and not after a long render. Looping an empty file would never end.
        if len(decode_audio(music_path, seconds=1)) == 0:
            raise MediaError(f"No sound in music file: {music_path}")

        self.music_path = music_path
        self.volume = volume
        self.fade_in = fade_in
        self.fade_out = fade_out

    def add_sound_at_time(self, sound: str | np.ndarray, time: float, volume: float = 1.0) -> None:
        """
        Add a sound effect at a specific time.

        Args:
            sound: Sound file path, or mono 16-bit samples at 44.1 kHz
            time: Time (seconds)
            volume: Volume level
        """
        self._sound_events.append((time, sound, volume))

    def get_sound_events(self) -> list[tuple[float, str | np.ndarray, float]]:
        """Get all sound events, ordered by time."""
        return sorted(self._sound_events, key=lambda event: event[0])

    def clear_sounds(self) -> None:
        """Clear sound events."""
        self._sound_events.clear()

    def has_audio(self) -> bool:
        """Is there anything to add to the video?"""
        return self.music_path is not None or len(self._sound_events) > 0

    def mix_effects(self, duration: float) -> np.ndarray:
        """Mix all sound events into one mono 16-bit track of the given length."""
        track = np.zeros(int(duration * SAMPLE_RATE), dtype=np.float32)
        decoded: dict[str, np.ndarray] = {}

        for time, sound, volume in self._sound_events:
            if isinstance(sound, str):
                if sound not in decoded:
                    decoded[sound] = decode_audio(sound)
                sound = decoded[sound]
            start = int(time * SAMPLE_RATE)
            samples = sound[: max(0, len(track) - start)]
            track[start : start + len(samples)] += samples * volume

        return np.clip(track, -32768, 32767).astype(np.int16)

    def attach_to(self, video_path: str, duration: float) -> None:
        """
        Add the collected audio to a video file, in place.

        Args:
            video_path: Video file path
            duration: Video duration (seconds)
        """
        if not self.has_audio():
            return

        with tempfile.TemporaryDirectory() as directory:
            effects_path = None
            if self._sound_events:
                effects_path = os.path.join(directory, "effects.wav")
                with wave.open(effects_path, "wb") as handle:
                    handle.setnchannels(1)
                    handle.setsampwidth(2)
                    handle.setframerate(SAMPLE_RATE)
                    handle.writeframes(self.mix_effects(duration).tobytes())

            add_audio(
                video_path,
                duration,
                music_path=self.music_path,
                volume=self.volume,
                fade_in=self.fade_in,
                fade_out=self.fade_out,
                effects_path=effects_path,
            )
