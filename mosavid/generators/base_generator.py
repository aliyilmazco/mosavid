"""
Base Video Generator - Base video generator class
"""

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

import numpy as np
from tqdm import tqdm

from mosavid.audio.audio_manager import AudioManager
from mosavid.core.fitting import fit_frame
from mosavid.core.mosaic_engine import MosaicEngine
from mosavid.effects.progress_indicator import ProgressIndicator
from mosavid.effects.text_overlay import TextOverlay
from mosavid.media import VideoWriter

logger = logging.getLogger(__name__)


def progress_bar(*args, **kwargs) -> tqdm:
    """tqdm, but silent when only errors are logged (--quiet)."""
    return tqdm(*args, disable=logger.getEffectiveLevel() > logging.WARNING, **kwargs)


@dataclass
class VideoConfig:
    """Video configuration."""

    width: int = 1920
    height: int = 1080
    fps: int = 30
    output_path: str = "output.mp4"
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

    def set_text_overlay(self, text_overlay: TextOverlay) -> None:
        """Set text overlay."""
        self.text_overlay = text_overlay

    def set_progress_indicator(self, progress_indicator: ProgressIndicator) -> None:
        """Set progress indicator."""
        self.progress_indicator = progress_indicator

    def set_audio_manager(self, audio_manager: AudioManager) -> None:
        """Set audio manager."""
        self.audio_manager = audio_manager

    def _create_canvas(self) -> np.ndarray:
        """Create a blank canvas matching mosaic output dimensions."""
        output_w, output_h = self.mosaic_engine.output_dimensions
        return np.zeros((output_h, output_w, 3), dtype=np.uint8)

    def _original_image(self) -> np.ndarray:
        """Input image without the edge pixels that do not fill a whole tile."""
        output_w, output_h = self.mosaic_engine.output_dimensions
        return self.mosaic_engine.input_image[:output_h, :output_w]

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
        if self.config.progress_enabled:
            if self.progress_indicator is None:
                self.progress_indicator = ProgressIndicator(self.mosaic_engine.total_tiles)
            result = self.progress_indicator.render_on_frame(result, current_tile, current_time)

        # Text overlay
        if self.text_overlay and self.config.text_enabled:
            result = self.text_overlay.render_on_frame(result, current_time)

        return result

    def _fit(self, image: np.ndarray) -> np.ndarray:
        """Bring an image to the video dimensions without distorting it."""
        return fit_frame(image, self.config.width, self.config.height)

    def _write(self, writer: VideoWriter, image: np.ndarray, current_tile: int) -> None:
        """Fit an image, apply the effects and append it to the video."""
        current_time = writer.frame_count / self.config.fps
        # Effects may draw in place, so they never get the original array.
        frame = self._fit(image).copy()
        writer.write(self._apply_effects(frame, current_time, current_tile))

    def _open_writer(self) -> VideoWriter:
        """Create the video writer for the current config."""
        has_sound = self.audio_manager and self.config.audio_enabled
        return VideoWriter(
            self.config.output_path,
            self.config.width,
            self.config.height,
            self.config.fps,
            add_sound=self.audio_manager.attach_to if has_sound else None,
        )

    def _finish(self, frame_count: int) -> str:
        """Report the result."""
        logger.info(f"Video created: {self.config.output_path}")
        logger.info(f"  - Duration: {frame_count / self.config.fps:.1f} seconds")
        return self.config.output_path

    @abstractmethod
    def generate(self) -> str:
        """
        Generate video.

        Returns:
            Video file path
        """
