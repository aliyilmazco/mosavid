"""
Audio Manager - Background music management
"""

import logging
import os
from typing import Optional

import numpy as np

logger = logging.getLogger(__name__)


class AudioManager:
    """Audio management for video."""

    def __init__(self, music_path: Optional[str] = None):
        """
        Args:
            music_path: Background music file path
        """
        self.music_path = music_path
        self.volume = 0.5
        self.fade_in = 2.0
        self.fade_out = 2.0
        self._sound_events: list[tuple[float, str, float]] = []

    def set_background_music(
        self, music_path: str, volume: float = 0.5, fade_in: float = 2.0, fade_out: float = 2.0
    ) -> None:
        """
        Set background music.

        Args:
            music_path: Music file path
            volume: Volume level (0.0 - 1.0)
            fade_in: Fade-in duration (seconds)
            fade_out: Fade-out duration (seconds)
        """
        if not os.path.exists(music_path):
            raise FileNotFoundError(f"Music file not found: {music_path}")

        self.music_path = music_path
        self.volume = volume
        self.fade_in = fade_in
        self.fade_out = fade_out

    def add_sound_at_time(self, sound_path: str, time: float, volume: float = 1.0) -> None:
        """
        Add sound effect at a specific time.

        Args:
            sound_path: Sound file path
            time: Time (seconds)
            volume: Volume level
        """
        self._sound_events.append((time, sound_path, volume))

    def get_sound_events(self) -> list[tuple[float, str, float]]:
        """Get all sound events."""
        return sorted(self._sound_events, key=lambda x: x[0])

    def clear_sounds(self) -> None:
        """Clear sound events."""
        self._sound_events.clear()

    def compose_audio(self, duration: float, output_path: str, fps: int = 30) -> Optional[str]:
        """
        Create audio file (with moviepy).

        Args:
            duration: Video duration (seconds)
            output_path: Output audio file
            fps: Video FPS

        Returns:
            Audio file path or None
        """
        try:
            from moviepy.editor import AudioFileClip, CompositeAudioClip, concatenate_audioclips

            clips = []

            # Background music
            if self.music_path and os.path.exists(self.music_path):
                music = AudioFileClip(self.music_path)

                # Loop or trim based on duration
                if music.duration < duration:
                    # Loop
                    loops_needed = int(np.ceil(duration / music.duration))
                    music = concatenate_audioclips([music] * loops_needed)

                music = music.subclip(0, duration)

                # Set volume
                music = music.volumex(self.volume)

                # Fade effects
                if self.fade_in > 0:
                    music = music.audio_fadein(self.fade_in)
                if self.fade_out > 0:
                    music = music.audio_fadeout(self.fade_out)

                clips.append(music)

            # Sound effects
            for time, sound_path, volume in self._sound_events:
                if os.path.exists(sound_path) and time < duration:
                    sound = AudioFileClip(sound_path)
                    sound = sound.volumex(volume)
                    sound = sound.set_start(time)
                    clips.append(sound)

            if clips:
                final_audio = CompositeAudioClip(clips)
                final_audio = final_audio.set_duration(duration)
                final_audio.write_audiofile(output_path, fps=44100, verbose=False, logger=None)
                return output_path

            return None

        except ImportError:
            logger.warning("moviepy is not installed. Audio could not be created.")
            return None

    def has_audio(self) -> bool:
        """Does it have audio content?"""
        return self.music_path is not None or len(self._sound_events) > 0
