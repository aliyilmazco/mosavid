"""
Comparison Video Generator - Before-after comparison video
"""

import logging
from typing import Optional

import cv2
import numpy as np
from tqdm import tqdm

from core.mosaic_engine import MosaicEngine
from effects.transitions import TransitionEffect, TransitionType, create_split_view

from .base_generator import BaseVideoGenerator, VideoConfig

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

    def _resize_to_config(self, image: np.ndarray) -> np.ndarray:
        """Resize image to config dimensions."""
        return cv2.resize(image, (self.config.width, self.config.height))

    def generate(self) -> str:
        """
        Generate comparison video.

        Returns:
            Video file path
        """
        logger.info("Generating comparison video...")
        logger.info(f"  - Style: {self.comparison_style}")
        logger.info(f"  - Hold: {self.hold_duration}s, Transition: {self.transition_duration}s")

        # Prepare original and mosaic images
        original = self.mosaic_engine.input_image.copy()
        mosaic = self.mosaic_engine.generate_mosaic()

        # Equalize dimensions
        original = self._resize_to_config(original)
        mosaic = self._resize_to_config(mosaic)

        out = self._create_video_writer()

        frame_count = 0

        if self.comparison_style == "slider":
            # Slider mode - interactive split view
            frame_count = self._generate_slider_video(out, original, mosaic)
        else:
            # Standard transition mode
            frame_count = self._generate_transition_video(out, original, mosaic)

        out.release()

        if self.audio_manager:
            self._add_audio_to_video(self.config.output_path)

        duration = frame_count / self.config.fps
        logger.info(f"Video created: {self.config.output_path}")
        logger.info(f"  - Duration: {duration:.1f} seconds")

        return self.config.output_path

    def _generate_transition_video(
        self, out: cv2.VideoWriter, original: np.ndarray, mosaic: np.ndarray
    ) -> int:
        """Generate video with transitions."""
        frame_count = 0
        hold_frames = int(self.hold_duration * self.config.fps)
        transition_frames = int(self.transition_duration * self.config.fps)

        # 1. Show original
        logger.info("  Showing original image...")
        for _ in range(hold_frames):
            frame = self._apply_effects(original.copy(), frame_count / self.config.fps, 0)
            out.write(frame)
            frame_count += 1

        # 2. Transition from original to mosaic
        logger.info("  Applying transition...")
        for i in tqdm(range(transition_frames), desc="Transition"):
            progress = (i + 1) / transition_frames
            frame = self.transition.apply(original, mosaic, progress)
            frame = self._apply_effects(frame, frame_count / self.config.fps, 0)
            out.write(frame)
            frame_count += 1

        # 3. Show mosaic
        logger.info("  Showing mosaic...")
        for _ in range(hold_frames):
            frame = self._apply_effects(mosaic.copy(), frame_count / self.config.fps, 0)
            out.write(frame)
            frame_count += 1

        # 4. Transition back from mosaic to original
        logger.info("  Applying reverse transition...")
        for i in tqdm(range(transition_frames), desc="Reverse transition"):
            progress = (i + 1) / transition_frames
            frame = self.transition.apply(mosaic, original, progress)
            frame = self._apply_effects(frame, frame_count / self.config.fps, 0)
            out.write(frame)
            frame_count += 1

        # 5. Final original
        for _ in range(hold_frames // 2):
            frame = self._apply_effects(original.copy(), frame_count / self.config.fps, 0)
            out.write(frame)
            frame_count += 1

        return frame_count

    def _generate_slider_video(
        self, out: cv2.VideoWriter, original: np.ndarray, mosaic: np.ndarray
    ) -> int:
        """Generate slider (split view) video."""
        frame_count = 0
        total_duration = self.hold_duration * 2 + self.transition_duration * 2
        total_frames = int(total_duration * self.config.fps)

        logger.info("  Creating slider video...")

        for i in tqdm(range(total_frames), desc="Slider"):
            progress = i / total_frames

            # Slider position (0 -> 1 -> 0 movement)
            split_pos = progress * 2 if progress < 0.5 else 2 - progress * 2

            # Create split view
            frame = create_split_view(
                original, mosaic, split_position=split_pos, orientation="vertical", show_line=True
            )

            frame = self._apply_effects(frame, frame_count / self.config.fps, 0)
            out.write(frame)
            frame_count += 1

        return frame_count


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

    def _add_label(self, frame: np.ndarray, text: str, position: str) -> np.ndarray:
        """Add label on image."""
        result = frame.copy()
        h, w = frame.shape[:2]

        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 1.0
        thickness = 2
        (text_w, text_h), baseline = cv2.getTextSize(text, font, font_scale, thickness)

        x = 20 if position == "left" else w // 2 + self.gap // 2 + 20

        y = h - 30

        # Background
        cv2.rectangle(result, (x - 5, y - text_h - 5), (x + text_w + 5, y + 5), (0, 0, 0), -1)
        # Text
        cv2.putText(result, text, (x, y), font, font_scale, (255, 255, 255), thickness)

        return result

    def generate(self) -> str:
        """Generate side-by-side comparison video."""
        logger.info("Generating side-by-side comparison video...")

        original = self.mosaic_engine.input_image.copy()
        mosaic = self.mosaic_engine.generate_mosaic()

        # Combine side by side
        h = max(original.shape[0], mosaic.shape[0])
        w1, w2 = original.shape[1], mosaic.shape[1]
        total_w = w1 + self.gap + w2

        # Create canvas
        combined = np.zeros((h, total_w, 3), dtype=np.uint8)
        combined[: original.shape[0], :w1] = original
        combined[: mosaic.shape[0], w1 + self.gap :] = mosaic

        # Make gap gray
        combined[:, w1 : w1 + self.gap] = (100, 100, 100)

        # Resize to config dimensions
        combined = cv2.resize(combined, (self.config.width, self.config.height))

        # Labels
        if self.labels:
            combined = self._add_label(combined, "Original", "left")
            combined = self._add_label(combined, "Mosaic", "right")

        out = self._create_video_writer()

        total_frames = int(self.duration * self.config.fps)
        for _i in range(total_frames):
            out.write(combined)

        out.release()

        if self.audio_manager:
            self._add_audio_to_video(self.config.output_path)

        logger.info(f"Video created: {self.config.output_path}")
        return self.config.output_path
