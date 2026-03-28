"""
Timelapse Video Generator - Accelerated mosaic creation
"""

import logging
from typing import Optional

import cv2
import numpy as np
from tqdm import tqdm

from core.mosaic_engine import MosaicEngine
from effects.progress_indicator import ProgressIndicator

from .base_generator import BaseVideoGenerator, VideoConfig
from .speed_curve import SpeedCurve

logger = logging.getLogger(__name__)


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
            duration_seconds: Target video duration (seconds)
            placement_order: Placement order
            show_grid: Show tile grid
        """
        super().__init__(mosaic_engine, config)

        self.duration_seconds = duration_seconds
        self.placement_order = placement_order
        self.show_grid = show_grid

        # Calculate how many tiles to place per frame
        total_frames = int(duration_seconds * self.config.fps)
        self.tiles_per_frame = max(1, self.mosaic_engine.total_tiles // total_frames)

    def _draw_grid(self, frame: np.ndarray) -> np.ndarray:
        """Draw tile grid."""
        if not self.show_grid:
            return frame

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

    def generate(self) -> str:
        """
        Generate timelapse video.

        Returns:
            Video file path
        """
        logger.info("Generating timelapse video...")
        logger.info(f"  - Target duration: {self.duration_seconds} seconds")
        logger.info(f"  - Tiles per frame: {self.tiles_per_frame}")

        canvas = self._create_canvas()

        # Draw grid (at start)
        if self.show_grid:
            canvas = self._draw_grid(canvas)

        out = self._create_video_writer()

        if self.progress_indicator is None and self.config.progress_enabled:
            self.progress_indicator = ProgressIndicator(self.mosaic_engine.total_tiles)

        placements = list(self.mosaic_engine.generate_placement_sequence(self.placement_order))
        current_time = 0.0
        tile_count = 0
        frame_count = 0

        with tqdm(total=len(placements), desc="Creating timelapse") as pbar:
            batch = []
            for placement in placements:
                batch.append(placement)
                tile_count += 1

                if len(batch) >= self.tiles_per_frame:
                    # Place tiles
                    for p in batch:
                        self._place_tile(canvas, p)

                    # Create and write frame
                    frame = self._apply_effects(canvas.copy(), current_time, tile_count)
                    frame = self._resize_frame(frame)
                    out.write(frame)

                    current_time += 1.0 / self.config.fps
                    frame_count += 1
                    pbar.update(len(batch))
                    batch = []

            # Process remaining tiles
            if batch:
                for p in batch:
                    self._place_tile(canvas, p)

                frame = self._apply_effects(canvas.copy(), current_time, tile_count)
                frame = self._resize_frame(frame)
                out.write(frame)
                frame_count += 1
                pbar.update(len(batch))

        # End hold (2 seconds)
        for _ in range(self.config.fps * 2):
            frame = self._apply_effects(canvas.copy(), current_time, tile_count)
            frame = self._resize_frame(frame)
            out.write(frame)
            current_time += 1.0 / self.config.fps
            frame_count += 1

        out.release()

        if self.audio_manager:
            self._add_audio_to_video(self.config.output_path)

        actual_duration = frame_count / self.config.fps
        logger.info(f"Video created: {self.config.output_path}")
        logger.info(f"  - Actual duration: {actual_duration:.1f} seconds")
        logger.info(f"  - Total frames: {frame_count}")

        return self.config.output_path


class AdaptiveTimelapseGenerator(TimelapseVideoGenerator):
    """Adaptive timelapse - ease-in-out speed curve."""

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

    def _get_tiles_for_progress(self, progress: float) -> int:
        """Calculate tile count based on progress (ease-in-out bell curve)."""
        base = max(1, self.tiles_per_frame)
        if self.speed_curve.enabled:
            speed_mult = self.speed_curve.get_speed_multiplier(progress)
            return max(1, int(base * speed_mult * 4))
        # Legacy behavior: acceleration only
        accelerated = progress**self.acceleration
        return max(1, int(base * (1 + accelerated * 3)))

    def generate(self) -> str:
        """Generate adaptive timelapse."""
        logger.info("Generating adaptive timelapse video...")

        canvas = self._create_canvas()
        out = self._create_video_writer()

        if self.progress_indicator is None and self.config.progress_enabled:
            self.progress_indicator = ProgressIndicator(self.mosaic_engine.total_tiles)

        placements = list(self.mosaic_engine.generate_placement_sequence(self.placement_order))
        total = len(placements)
        current_time = 0.0
        tile_count = 0
        frame_count = 0
        idx = 0

        with tqdm(total=total, desc="Adaptive timelapse") as pbar:
            while idx < total:
                progress = idx / total
                tiles_this_frame = self._get_tiles_for_progress(progress)

                # Place tiles
                end_idx = min(idx + tiles_this_frame, total)
                for i in range(idx, end_idx):
                    p = placements[i]
                    self._place_tile(canvas, p)
                    tile_count += 1

                # Write frame
                frame = self._apply_effects(canvas.copy(), current_time, tile_count)
                frame = self._resize_frame(frame)
                out.write(frame)

                current_time += 1.0 / self.config.fps
                frame_count += 1
                pbar.update(end_idx - idx)
                idx = end_idx

        # End
        for _ in range(self.config.fps * 2):
            frame = self._apply_effects(canvas.copy(), current_time, tile_count)
            frame = self._resize_frame(frame)
            out.write(frame)
            current_time += 1.0 / self.config.fps
            frame_count += 1

        out.release()

        if self.audio_manager:
            self._add_audio_to_video(self.config.output_path)

        logger.info(f"Video created: {self.config.output_path}")
        return self.config.output_path
