"""
Satisfying Video Generator - ASMR-style tile placement video
"""

import logging
from typing import Optional

from tqdm import tqdm

from core.mosaic_engine import MosaicEngine
from effects.animations import AnimationType, EasingType, TileAnimator
from effects.progress_indicator import ProgressIndicator

from .base_generator import BaseVideoGenerator, VideoConfig
from .speed_curve import SpeedCurve

logger = logging.getLogger(__name__)


class SatisfyingVideoGenerator(BaseVideoGenerator):
    """Satisfying/ASMR-style mosaic video generator."""

    def __init__(
        self,
        mosaic_engine: MosaicEngine,
        config: Optional[VideoConfig] = None,
        tiles_per_second: float = 5.0,
        animation_type: AnimationType = AnimationType.DROP_IN,
        placement_order: str = "row_by_row",
        animation_frames: int = 6,
        speed_easing: bool = True,
    ):
        """
        Args:
            mosaic_engine: Mosaic engine
            config: Video configuration
            tiles_per_second: Tiles placed per second
            animation_type: Animation type
            placement_order: Placement order
            animation_frames: Number of animation frames
            speed_easing: Enable ease-in-out speed curve
        """
        super().__init__(mosaic_engine, config)

        self.tiles_per_second = tiles_per_second
        self.animation_type = animation_type
        self.placement_order = placement_order
        self.animation_frames = animation_frames
        self.speed_curve = SpeedCurve(enabled=speed_easing)

        self.animator = TileAnimator(
            animation_type=animation_type,
            duration_frames=animation_frames,
            easing=EasingType.EASE_OUT,
        )

    def _calculate_total_frames(self) -> int:
        """Calculate total frame count."""
        total_tiles = self.mosaic_engine.total_tiles
        frames_per_tile = self.config.fps / self.tiles_per_second
        return int(total_tiles * frames_per_tile) + self.animation_frames

    def generate(self) -> str:
        """
        Generate satisfying video.

        Returns:
            Video file path
        """
        logger.info("Generating satisfying video...")
        logger.info(f"  - Total tiles: {self.mosaic_engine.total_tiles}")
        logger.info(f"  - Animation: {self.animation_type.value}")
        logger.info(f"  - Order: {self.placement_order}")

        # Empty canvas
        canvas = self._create_canvas()

        # Video writer
        out = self._create_video_writer()

        # Frame timing
        frames_per_tile = self.config.fps / self.tiles_per_second
        current_time = 0.0
        frame_number = 0

        # Progress indicator
        if self.progress_indicator is None and self.config.progress_enabled:
            self.progress_indicator = ProgressIndicator(self.mosaic_engine.total_tiles)

        # Tile placement loop (lazy - process one by one without loading into memory)
        total_tiles = self.mosaic_engine.total_tiles

        # Precompute per-tile frame counts with easing
        tile_frame_counts = self.speed_curve.compute_frames_per_tile(
            total_tiles, frames_per_tile, self.animation_frames
        )

        with tqdm(total=total_tiles, desc="Processing tiles") as pbar:
            for tile_idx, placement in enumerate(
                self.mosaic_engine.generate_placement_sequence(self.placement_order)
            ):
                # Animation frames
                for anim_frame in self.animator.get_animation_frames(
                    placement.component_image, placement.x, placement.y, self.mosaic_engine.stride
                ):
                    # Apply animation
                    canvas = self.animator.apply_animation_frame(
                        canvas, anim_frame, self.mosaic_engine.stride
                    )

                    # Apply effects
                    frame = self._apply_effects(canvas.copy(), current_time, placement.tile_number)

                    # Resize and write
                    frame = self._resize_frame(frame)
                    out.write(frame)

                    current_time += 1.0 / self.config.fps
                    frame_number += 1

                # Hold frames after tile placement (dynamic with easing)
                current_fpt = tile_frame_counts[tile_idx]
                hold_frames = max(0, int(current_fpt) - self.animation_frames)
                if hold_frames > 0:
                    # Permanently add final state to canvas
                    self._place_tile(canvas, placement)

                    for _ in range(hold_frames):
                        frame = self._apply_effects(
                            canvas.copy(), current_time, placement.tile_number
                        )
                        frame = self._resize_frame(frame)
                        out.write(frame)
                        current_time += 1.0 / self.config.fps
                        frame_number += 1
                else:
                    # Permanently add tile
                    self._place_tile(canvas, placement)

                pbar.update(1)

        # Final frames (to show completion)
        for _ in range(self.config.fps):  # Hold for 1 second
            frame = self._apply_effects(canvas.copy(), current_time, self.mosaic_engine.total_tiles)
            frame = self._resize_frame(frame)
            out.write(frame)
            current_time += 1.0 / self.config.fps

        out.release()

        # Add audio
        if self.audio_manager:
            self._add_audio_to_video(self.config.output_path)

        logger.info(f"Video created: {self.config.output_path}")
        logger.info(f"  - Total frames: {frame_number}")
        logger.info(f"  - Duration: {current_time:.1f} seconds")

        return self.config.output_path


class FastSatisfyingGenerator(SatisfyingVideoGenerator):
    """Fast satisfying video - without animation."""

    def __init__(
        self,
        mosaic_engine: MosaicEngine,
        config: Optional[VideoConfig] = None,
        tiles_per_frame: int = 1,
        placement_order: str = "row_by_row",
        speed_easing: bool = True,
    ):
        super().__init__(
            mosaic_engine,
            config,
            tiles_per_second=config.fps if config else 30,
            animation_type=AnimationType.NONE,
            placement_order=placement_order,
            animation_frames=1,
            speed_easing=speed_easing,
        )
        self.tiles_per_frame = tiles_per_frame

    def generate(self) -> str:
        """Generate fast video - multiple tiles per frame."""
        logger.info("Generating fast satisfying video...")

        canvas = self._create_canvas()
        out = self._create_video_writer()

        current_time = 0.0
        tile_count = 0
        total_tiles = self.mosaic_engine.total_tiles

        if self.progress_indicator is None and self.config.progress_enabled:
            self.progress_indicator = ProgressIndicator(total_tiles)

        with tqdm(total=total_tiles, desc="Processing tiles") as pbar:
            batch = []
            for placement in self.mosaic_engine.generate_placement_sequence(self.placement_order):
                batch.append(placement)
                tile_count += 1

                # Dynamic batch size with easing
                progress = tile_count / total_tiles
                speed_mult = self.speed_curve.get_speed_multiplier(progress)
                dynamic_batch = max(1, int(self.tiles_per_frame * speed_mult))

                if len(batch) >= dynamic_batch:
                    # Place all tiles in batch
                    for p in batch:
                        self._place_tile(canvas, p)

                    # Write frame
                    frame = self._apply_effects(canvas.copy(), current_time, tile_count)
                    frame = self._resize_frame(frame)
                    out.write(frame)

                    current_time += 1.0 / self.config.fps
                    pbar.update(len(batch))
                    batch = []

            # Process remaining tiles
            if batch:
                for p in batch:
                    self._place_tile(canvas, p)

                frame = self._apply_effects(canvas.copy(), current_time, tile_count)
                frame = self._resize_frame(frame)
                out.write(frame)
                pbar.update(len(batch))

        # End hold
        for _ in range(self.config.fps):
            frame = self._apply_effects(canvas.copy(), current_time, tile_count)
            frame = self._resize_frame(frame)
            out.write(frame)
            current_time += 1.0 / self.config.fps

        out.release()

        if self.audio_manager:
            self._add_audio_to_video(self.config.output_path)

        logger.info(f"Video created: {self.config.output_path}")
        return self.config.output_path
