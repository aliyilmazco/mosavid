"""
Satisfying Video Generator - ASMR-style tile placement video
"""

import logging
from typing import Optional

import cv2

from mosavid.audio.sound_effects import SoundEffectManager
from mosavid.core.mosaic_engine import MosaicEngine
from mosavid.effects.animations import AnimationType, EasingType, TileAnimator

from .base_generator import BaseVideoGenerator, VideoConfig, progress_bar
from .speed_curve import SpeedCurve

logger = logging.getLogger(__name__)

HOLD_SECONDS = 1.0  # Finished mosaic
INTRO_SECONDS = 1.5  # Original image, then a fade to the empty canvas
OUTRO_SECONDS = 2.0  # Crossfade back to the original image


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
        intro: bool = False,
        outro: bool = False,
        sound_effects: Optional[SoundEffectManager] = None,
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
            intro: Start with the original image
            outro: End with a crossfade to the original image
            sound_effects: Plays a sound for the placed tiles (needs an audio manager)
        """
        super().__init__(mosaic_engine, config)

        self.tiles_per_second = tiles_per_second
        self.animation_type = animation_type
        self.placement_order = placement_order
        self.animation_frames = 1 if animation_type == AnimationType.NONE else animation_frames
        self.speed_curve = SpeedCurve(enabled=speed_easing)
        self.intro = intro
        self.outro = outro
        self.sound_effects = sound_effects

        self.animator = TileAnimator(
            animation_type=animation_type,
            duration_frames=self.animation_frames,
            easing=EasingType.EASE_OUT,
        )

    @staticmethod
    def extra_seconds(intro: bool = False, outro: bool = False) -> float:
        """Video time that is not spent on placing tiles."""
        return HOLD_SECONDS + INTRO_SECONDS * intro + OUTRO_SECONDS * outro

    def generate(self) -> str:
        """
        Generate satisfying video.

        Returns:
            Video file path
        """
        fps = self.config.fps
        total_tiles = self.mosaic_engine.total_tiles
        stride = self.mosaic_engine.stride

        logger.info("Generating satisfying video...")
        logger.info(f"  - Total tiles: {total_tiles}")
        logger.info(f"  - Animation: {self.animation_type.value}")
        logger.info(f"  - Order: {self.placement_order}")

        starts = self.speed_curve.start_frames(total_tiles, fps / self.tiles_per_second)
        build_frames = max(
            int(starts[-1]) + self.animation_frames,
            round(total_tiles * fps / self.tiles_per_second),
        )
        placements = self.mosaic_engine.generate_placement_sequence(self.placement_order)

        canvas = self._create_canvas()  # Only finished tiles, so animations leave no trace
        moving = []  # (placement, remaining animation frames)
        placed = 0

        with self._open_writer() as writer:
            if self.intro:
                self._write_intro(writer, canvas)
            build_start = writer.frame_count

            with progress_bar(total=total_tiles, desc="Processing tiles") as pbar:
                for frame_number in range(build_frames):
                    while placed < total_tiles and int(starts[placed]) <= frame_number:
                        placement = next(placements)
                        frames = self.animator.get_animation_frames(
                            placement.component_image, placement.x, placement.y, stride
                        )
                        moving.append((placement, frames, frame_number + self.animation_frames))
                        placed += 1
                        pbar.update(1)

                    picture = canvas.copy() if moving else canvas
                    still_moving = []
                    for placement, frames, end_frame in moving:
                        if frame_number + 1 >= end_frame:
                            self._place_tile(canvas, placement)
                            self._place_tile(picture, placement)
                        else:
                            still_moving.append((placement, frames, end_frame))
                            self.animator.draw_animation_frame(picture, next(frames), stride)
                    moving = still_moving

                    self._write(writer, picture, placed)

            for _ in range(round(HOLD_SECONDS * fps)):
                self._write(writer, canvas, total_tiles)
            if self.outro:
                self._write_outro(writer, canvas)
            frame_count = writer.frame_count

            # Before the writer closes, because that is when the sound is added to the video
            if self.sound_effects and self.audio_manager:
                landing = build_start + self.animation_frames - 1
                times = [(int(start) + landing) / fps for start in starts]
                for event in self.sound_effects.generate_placement_sounds(times):
                    self.audio_manager.add_sound_at_time(event.sound, event.time, event.volume)

        return self._finish(frame_count)

    def _write_intro(self, writer, canvas) -> None:
        """Show the original image, then fade it out to the empty canvas."""
        original = self._original_image()
        frames = round(INTRO_SECONDS * self.config.fps)
        fade = max(1, frames // 3)
        for index in range(frames):
            progress = max(0.0, (index + 1 - (frames - fade)) / fade)
            picture = cv2.addWeighted(original, 1 - progress, canvas, progress, 0)
            self._write(writer, picture, 0)

    def _write_outro(self, writer, canvas) -> None:
        """Fade from the finished mosaic back to the original image and hold it."""
        original = self._original_image()
        frames = round(OUTRO_SECONDS * self.config.fps)
        fade = max(1, frames // 2)
        for index in range(frames):
            progress = min(1.0, (index + 1) / fade)
            picture = cv2.addWeighted(canvas, 1 - progress, original, progress, 0)
            self._write(writer, picture, self.mosaic_engine.total_tiles)


class FastSatisfyingGenerator(SatisfyingVideoGenerator):
    """Fast satisfying video - without animation."""

    def __init__(
        self,
        mosaic_engine: MosaicEngine,
        config: Optional[VideoConfig] = None,
        duration_seconds: float = 8.0,
        placement_order: str = "row_by_row",
        speed_easing: bool = True,
    ):
        build_seconds = max(0.5, duration_seconds - self.extra_seconds())
        super().__init__(
            mosaic_engine,
            config,
            tiles_per_second=mosaic_engine.total_tiles / build_seconds,
            animation_type=AnimationType.NONE,
            placement_order=placement_order,
            speed_easing=speed_easing,
        )
