"""
Timelapse Video Generator - Accelerated mosaic creation
"""

import logging
from typing import Optional

import cv2
import numpy as np

from mosavid.core.mosaic_engine import MosaicEngine

from .base_generator import BaseVideoGenerator, VideoConfig, progress_bar
from .speed_curve import SpeedCurve

logger = logging.getLogger(__name__)

MAX_HOLD_SECONDS = 2.0  # Finished mosaic at the end


class TimelapseVideoGenerator(BaseVideoGenerator):
    """Timelapse/accelerated mosaic video generator."""

    def __init__(
        self,
        mosaic_engine: MosaicEngine,
        config: Optional[VideoConfig] = None,
        duration_seconds: float = 30.0,
        placement_order: str = "row_by_row",
        show_grid: bool = False,
    ):
        """
        Args:
            mosaic_engine: Mosaic engine
            config: Video configuration
            duration_seconds: Video duration (seconds), including the hold at the end
            placement_order: Placement order
            show_grid: Show tile grid
        """
        super().__init__(mosaic_engine, config)

        self.duration_seconds = duration_seconds
        self.placement_order = placement_order
        self.show_grid = show_grid

    def _draw_grid(self, frame: np.ndarray) -> np.ndarray:
        """Draw tile grid."""
        result = frame.copy()
        h, w = frame.shape[:2]
        stride = self.mosaic_engine.stride

        # Vertical lines
        for x in range(0, w, stride):
            cv2.line(result, (x, 0), (x, h), (50, 50, 50), 1)

        # Horizontal lines
        for y in range(0, h, stride):
            cv2.line(result, (0, y), (w, y), (50, 50, 50), 1)

        return result

    def _speed_at(self, progress: float) -> float:
        """Relative placement speed at a point of the build (0.0 - 1.0)."""
        return 1.0

    def _tiles_after_frame(self, build_frames: int) -> list[int]:
        """Total number of placed tiles after every frame of the build."""
        speeds = [self._speed_at((frame + 0.5) / build_frames) for frame in range(build_frames)]
        share = np.cumsum(speeds) / np.sum(speeds)
        return np.round(share * self.mosaic_engine.total_tiles).astype(int).tolist()

    def generate(self) -> str:
        """
        Generate timelapse video.

        Returns:
            Video file path
        """
        fps = self.config.fps
        total_frames = max(2, round(self.duration_seconds * fps))
        hold_frames = round(min(MAX_HOLD_SECONDS, self.duration_seconds / 4) * fps)
        build_frames = total_frames - hold_frames
        total_tiles = self.mosaic_engine.total_tiles

        logger.info("Generating timelapse video...")
        logger.info(f"  - Target duration: {self.duration_seconds} seconds")

        canvas = self._create_canvas()
        if self.show_grid:
            canvas = self._draw_grid(canvas)

        placements = self.mosaic_engine.generate_placement_sequence(self.placement_order)
        placed = 0

        with (
            self._open_writer() as writer,
            progress_bar(total=total_tiles, desc="Creating timelapse") as pbar,
        ):
            for target in self._tiles_after_frame(build_frames):
                pbar.update(target - placed)
                while placed < target:
                    self._place_tile(canvas, next(placements))
                    placed += 1
                self._write(writer, canvas, placed)

            for _ in range(hold_frames):
                self._write(writer, canvas, placed)
            frame_count = writer.frame_count

        return self._finish(frame_count)


class AdaptiveTimelapseGenerator(TimelapseVideoGenerator):
    """Adaptive timelapse - the placement speed changes during the build."""

    def __init__(
        self,
        mosaic_engine: MosaicEngine,
        config: Optional[VideoConfig] = None,
        duration_seconds: float = 30.0,
        placement_order: str = "row_by_row",
        acceleration: float = 2.0,
        speed_easing: bool = True,
    ):
        super().__init__(mosaic_engine, config, duration_seconds, placement_order)
        self.acceleration = acceleration
        self.speed_curve = SpeedCurve(enabled=speed_easing)

    def _speed_at(self, progress: float) -> float:
        """Ease in and out, or only speed up when easing is disabled."""
        if self.speed_curve.enabled:
            return self.speed_curve.get_speed_multiplier(progress)
        return 1 + 3 * progress**self.acceleration
