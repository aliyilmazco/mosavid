"""
Base Video Generator - Base video generator class
"""

import logging
import os
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np

from audio.audio_manager import AudioManager
from core.mosaic_engine import MosaicEngine
from effects.progress_indicator import ProgressIndicator
from effects.text_overlay import TextOverlay

logger = logging.getLogger(__name__)


@dataclass
class VideoConfig:
    """Video configuration."""

    width: int = 1920
    height: int = 1080
    fps: int = 30
    output_path: str = "output.mp4"
    codec: str = "mp4v"
    audio_enabled: bool = True
    text_enabled: bool = True
    progress_enabled: bool = False


class BaseVideoGenerator(ABC):
    """Base class for all video generators."""

    def __init__(self, mosaic_engine: MosaicEngine, config: Optional[VideoConfig] = None):
        """
        Args:
            mosaic_engine: Mosaic engine
            config: Video configuration
        """
        self.mosaic_engine = mosaic_engine
        self.config = config or VideoConfig()

        self.text_overlay: Optional[TextOverlay] = None
        self.progress_indicator: Optional[ProgressIndicator] = None
        self.audio_manager: Optional[AudioManager] = None

        self._frames: list[np.ndarray] = []

    def set_text_overlay(self, text_overlay: TextOverlay) -> None:
        """Set text overlay."""
        self.text_overlay = text_overlay

    def set_progress_indicator(self, progress_indicator: ProgressIndicator) -> None:
        """Set progress indicator."""
        self.progress_indicator = progress_indicator

    def set_audio_manager(self, audio_manager: AudioManager) -> None:
        """Set audio manager."""
        self.audio_manager = audio_manager

    def _create_video_writer(self) -> cv2.VideoWriter:
        """Create a VideoWriter with current config, creating output directory if needed."""
        output_dir = os.path.dirname(self.config.output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)

        fourcc = cv2.VideoWriter_fourcc(*self.config.codec)
        writer = cv2.VideoWriter(
            self.config.output_path,
            fourcc,
            self.config.fps,
            (self.config.width, self.config.height),
        )
        if not writer.isOpened():
            raise ValueError(
                f"Failed to create video writer: {self.config.output_path} "
                f"(codec={self.config.codec}, {self.config.width}x{self.config.height})"
            )
        return writer

    def _create_canvas(self) -> np.ndarray:
        """Create a blank canvas matching mosaic output dimensions."""
        output_w, output_h = self.mosaic_engine.output_dimensions
        return np.zeros((output_h, output_w, 3), dtype=np.uint8)

    def _place_tile(self, canvas: np.ndarray, placement) -> None:
        """Place a tile on the canvas."""
        stride = self.mosaic_engine.stride
        canvas[
            placement.y : placement.y + stride,
            placement.x : placement.x + stride,
        ] = placement.component_image

    def _apply_effects(
        self, frame: np.ndarray, current_time: float, current_tile: int
    ) -> np.ndarray:
        """
        Apply effects on frame.

        Args:
            frame: BGR frame
            current_time: Current time (seconds)
            current_tile: Current tile number

        Returns:
            Frame with effects applied
        """
        result = frame

        # Progress indicator
        if self.progress_indicator and self.config.progress_enabled:
            result = self.progress_indicator.render_on_frame(result, current_tile)

        # Text overlay
        if self.text_overlay and self.config.text_enabled:
            result = self.text_overlay.render_on_frame(result, current_time)

        return result

    def _resize_frame(self, frame: np.ndarray) -> np.ndarray:
        """Resize frame to target dimensions."""
        h, w = frame.shape[:2]

        if w == self.config.width and h == self.config.height:
            return frame

        return cv2.resize(frame, (self.config.width, self.config.height))

    def _write_video(self, frames: list[np.ndarray]) -> str:
        """
        Write frames to video file.

        Args:
            frames: List of frames

        Returns:
            Video file path
        """
        if not frames:
            raise ValueError("Frame list is empty!")

        fourcc = cv2.VideoWriter_fourcc(*self.config.codec)
        out = cv2.VideoWriter(
            self.config.output_path,
            fourcc,
            self.config.fps,
            (self.config.width, self.config.height),
        )

        if not out.isOpened():
            raise ValueError(f"Failed to create video writer: {self.config.output_path}")

        for frame in frames:
            resized = self._resize_frame(frame)
            out.write(resized)

        out.release()

        return self.config.output_path

    def _add_audio_to_video(self, video_path: str) -> str:
        """
        Add audio to video.

        Args:
            video_path: Video file path

        Returns:
            Final video path
        """
        if not self.audio_manager or not self.audio_manager.has_audio():
            return video_path

        try:
            from moviepy.editor import AudioFileClip, VideoFileClip

            video = VideoFileClip(video_path)
            try:
                duration = video.duration

                # Create audio file
                temp_audio = video_path.replace(".mp4", "_temp_audio.mp3")
                audio_path = self.audio_manager.compose_audio(duration, temp_audio)

                if audio_path:
                    audio = AudioFileClip(audio_path)
                    video = video.set_audio(audio)

                    # Final video output
                    output_path = video_path.replace(".mp4", "_with_audio.mp4")
                    video.write_videofile(output_path, codec="libx264", audio_codec="aac")

                    # Cleanup
                    if os.path.exists(temp_audio):
                        os.remove(temp_audio)
                    if os.path.exists(video_path):
                        os.remove(video_path)

                    # Rename
                    os.rename(output_path, video_path)
            finally:
                video.close()

            return video_path

        except ImportError:
            logger.warning("moviepy is not installed, audio could not be added.")
            return video_path

    @abstractmethod
    def generate(self) -> str:
        """
        Generate video.

        Returns:
            Video file path
        """
        pass

    def get_frame_count(self) -> int:
        """Calculate total frame count."""
        return len(self._frames)
