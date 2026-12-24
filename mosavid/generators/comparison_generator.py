"""
Comparison Video Generator - Before-after comparison video
"""

import logging
from typing import Optional

import cv2
import numpy as np

from mosavid.core.fitting import content_box
from mosavid.core.mosaic_engine import MosaicEngine
from mosavid.effects.transitions import TransitionEffect, TransitionType, create_split_view
from mosavid.media import VideoWriter

from .base_generator import BaseVideoGenerator, VideoConfig, progress_bar

logger = logging.getLogger(__name__)


class ComparisonVideoGenerator(BaseVideoGenerator):
    """Before-after comparison video generator."""

    def __init__(
        self,
        mosaic_engine: MosaicEngine,
        config: Optional[VideoConfig] = None,
        comparison_style: str = "wipe",
        hold_duration: float = 3.0,
        transition_duration: float = 2.0,
    ):
        """
        Args:
            mosaic_engine: Mosaic engine
            config: Video configuration
            comparison_style: Comparison style ('wipe', 'split', 'fade', 'slider')
            hold_duration: Hold duration for each view (seconds)
            transition_duration: Transition duration (seconds)
        """
        super().__init__(mosaic_engine, config)

        self.comparison_style = comparison_style
        self.hold_duration = hold_duration
        self.transition_duration = transition_duration

        # Transition effect
        transition_map = {
            "wipe": TransitionType.WIPE_LEFT,
            "fade": TransitionType.FADE,
            "slide": TransitionType.SLIDE,
            "dissolve": TransitionType.DISSOLVE,
        }
        transition_type = transition_map.get(comparison_style, TransitionType.WIPE_LEFT)
        self.transition = TransitionEffect(
            transition_type=transition_type,
            duration_frames=int(transition_duration * self.config.fps),
        )

    def generate(self) -> str:
        """
        Generate comparison video.

        Returns:
            Video file path
        """
        logger.info("Generating comparison video...")
        logger.info(f"  - Style: {self.comparison_style}")
        logger.info(f"  - Hold: {self.hold_duration}s, Transition: {self.transition_duration}s")

        # Both have the same size, so they line up during the transition
        original = self._fit(self._original_image())
        mosaic = self._fit(self.mosaic_engine.generate_mosaic())

        with self._open_writer() as writer:
            if self.comparison_style == "slider":
                self._generate_slider_video(writer, original, mosaic)
            else:
                self._generate_transition_video(writer, original, mosaic)
            frame_count = writer.frame_count

        return self._finish(frame_count)

    def _generate_transition_video(
        self, writer: VideoWriter, original: np.ndarray, mosaic: np.ndarray
    ) -> None:
        """Generate video with transitions."""
        hold_frames = int(self.hold_duration * self.config.fps)
        transition_frames = int(self.transition_duration * self.config.fps)

        # 1. Show original
        logger.info("  Showing original image...")
        for _ in range(hold_frames):
            self._write(writer, original, 0)

        # 2. Transition from original to mosaic
        logger.info("  Applying transition...")
        for i in progress_bar(range(transition_frames), desc="Transition"):
            progress = (i + 1) / transition_frames
            frame = self.transition.apply(original, mosaic, progress)
            self._write(writer, frame, 0)

        # 3. Show mosaic
        logger.info("  Showing mosaic...")
        for _ in range(hold_frames):
            self._write(writer, mosaic, 0)

        # 4. Transition back from mosaic to original
        logger.info("  Applying reverse transition...")
        for i in progress_bar(range(transition_frames), desc="Reverse transition"):
            progress = (i + 1) / transition_frames
            frame = self.transition.apply(mosaic, original, progress)
            self._write(writer, frame, 0)

        # 5. Final original
        for _ in range(hold_frames // 2):
            self._write(writer, original, 0)

    def _generate_slider_video(
        self, writer: VideoWriter, original: np.ndarray, mosaic: np.ndarray
    ) -> None:
        """Generate slider (split view) video."""
        total_duration = self.hold_duration * 2 + self.transition_duration * 2
        total_frames = int(total_duration * self.config.fps)

        logger.info("  Creating slider video...")

        for i in progress_bar(range(total_frames), desc="Slider"):
            progress = i / total_frames

            # Slider position (0 -> 1 -> 0 movement)
            split_pos = progress * 2 if progress < 0.5 else 2 - progress * 2

            # Create split view
            frame = create_split_view(
                original, mosaic, split_position=split_pos, orientation="vertical", show_line=True
            )

            self._write(writer, frame, 0)


class SideBySideGenerator(BaseVideoGenerator):
    """Side-by-side comparison video generator."""

    def __init__(
        self,
        mosaic_engine: MosaicEngine,
        config: Optional[VideoConfig] = None,
        duration: float = 5.0,
        gap: int = 10,
        labels: bool = True,
    ):
        """
        Args:
            mosaic_engine: Mosaic engine
            config: Video configuration
            duration: Video duration
            gap: Gap between images
            labels: Whether to show labels
        """
        super().__init__(mosaic_engine, config)
        self.duration = duration
        self.gap = gap
        self.labels = labels

    def _add_label(self, frame: np.ndarray, text: str, x: int, bottom: int) -> None:
        """Draw a label just above the bottom edge of an image."""
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = max(0.4, self.config.height / 1080)
        thickness = max(1, round(2 * font_scale))
        (text_w, text_h), _ = cv2.getTextSize(text, font, font_scale, thickness)
        y = bottom - 20

        cv2.rectangle(frame, (x - 5, y - text_h - 5), (x + text_w + 5, y + 5), (0, 0, 0), -1)
        cv2.putText(frame, text, (x, y), font, font_scale, (255, 255, 255), thickness)

    def generate(self) -> str:
        """Generate side-by-side comparison video."""
        logger.info("Generating side-by-side comparison video...")

        original = self._original_image()
        mosaic = self.mosaic_engine.generate_mosaic()
        height, width = original.shape[:2]

        divider = np.full((height, self.gap, 3), 100, dtype=np.uint8)
        combined = np.hstack([original, divider, mosaic])
        frame = self._fit(combined).copy()

        if self.labels:
            x, y, box_width, box_height = content_box(
                combined.shape[1], height, self.config.width, self.config.height
            )
            mosaic_x = x + round((width + self.gap) * box_width / combined.shape[1])
            self._add_label(frame, "Original", x + 20, y + box_height)
            self._add_label(frame, "Mosaic", mosaic_x + 20, y + box_height)

        with self._open_writer() as writer:
            for _ in range(int(self.duration * self.config.fps)):
                self._write(writer, frame, 0)
            frame_count = writer.frame_count

        return self._finish(frame_count)
