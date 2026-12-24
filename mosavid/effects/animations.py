"""
Animations - Tile placement animations
"""

from collections.abc import Generator
from dataclasses import dataclass
from enum import Enum

import cv2
import numpy as np


class AnimationType(Enum):
    """Animation types."""

    NONE = "none"
    DROP_IN = "drop_in"
    FADE_IN = "fade_in"
    SLIDE_IN = "slide_in"
    POP = "pop"
    SCALE_UP = "scale_up"
    ROTATE_IN = "rotate_in"


class EasingType(Enum):
    """Easing functions."""

    LINEAR = "linear"
    EASE_IN = "ease_in"
    EASE_OUT = "ease_out"
    EASE_IN_OUT = "ease_in_out"
    BOUNCE = "bounce"


@dataclass
class AnimationFrame:
    """A single animation frame."""

    tile_image: np.ndarray
    x: int
    y: int
    opacity: float
    scale: float
    rotation: float


class TileAnimator:
    """Tile placement animations."""

    def __init__(
        self,
        animation_type: AnimationType = AnimationType.DROP_IN,
        duration_frames: int = 6,
        easing: EasingType = EasingType.EASE_OUT,
    ):
        """
        Args:
            animation_type: Animation type
            duration_frames: Animation duration (number of frames)
            easing: Easing function
        """
        self.animation_type = animation_type
        self.duration_frames = duration_frames
        self.easing = easing

    def apply_easing(self, t: float) -> float:
        """
        Apply easing function.

        Args:
            t: Progress (0.0 - 1.0)

        Returns:
            Eased value
        """
        if self.easing == EasingType.LINEAR:
            return t

        elif self.easing == EasingType.EASE_IN:
            return t * t

        elif self.easing == EasingType.EASE_OUT:
            return 1 - (1 - t) ** 2

        elif self.easing == EasingType.EASE_IN_OUT:
            if t < 0.5:
                return 2 * t * t
            else:
                return 1 - ((-2 * t + 2) ** 2) / 2

        elif self.easing == EasingType.BOUNCE:
            if t < 0.5:
                return 8 * t * t * t * t
            else:
                return 1 - ((-2 * t + 2) ** 4) / 2

        return t

    def get_animation_frames(
        self, tile_image: np.ndarray, target_x: int, target_y: int, tile_size: int
    ) -> Generator[AnimationFrame, None, None]:
        """
        Generate tile placement animation frames.

        Args:
            tile_image: Tile image
            target_x: Target X position
            target_y: Target Y position
            tile_size: Tile size

        Yields:
            AnimationFrame objects
        """
        if self.animation_type == AnimationType.NONE:
            yield AnimationFrame(
                tile_image=tile_image, x=target_x, y=target_y, opacity=1.0, scale=1.0, rotation=0.0
            )
            return

        for frame_num in range(self.duration_frames):
            progress = (frame_num + 1) / self.duration_frames
            eased = self.apply_easing(progress)

            if self.animation_type == AnimationType.DROP_IN:
                # Drop from above
                start_y = target_y - tile_size * 2
                current_y = int(start_y + (target_y - start_y) * eased)
                yield AnimationFrame(
                    tile_image=tile_image,
                    x=target_x,
                    y=current_y,
                    opacity=eased,
                    scale=1.0,
                    rotation=0.0,
                )

            elif self.animation_type == AnimationType.FADE_IN:
                # Fade in
                yield AnimationFrame(
                    tile_image=tile_image,
                    x=target_x,
                    y=target_y,
                    opacity=eased,
                    scale=1.0,
                    rotation=0.0,
                )

            elif self.animation_type == AnimationType.SLIDE_IN:
                # Slide in from right
                start_x = target_x + tile_size * 2
                current_x = int(start_x + (target_x - start_x) * eased)
                yield AnimationFrame(
                    tile_image=tile_image,
                    x=current_x,
                    y=target_y,
                    opacity=eased,
                    scale=1.0,
                    rotation=0.0,
                )

            elif self.animation_type == AnimationType.POP:
                # Scale up with overshoot
                if progress < 0.7:
                    scale = (progress / 0.7) * 1.2
                else:
                    scale = 1.2 - (progress - 0.7) / 0.3 * 0.2
                yield AnimationFrame(
                    tile_image=tile_image,
                    x=target_x,
                    y=target_y,
                    opacity=min(eased * 1.5, 1.0),
                    scale=scale,
                    rotation=0.0,
                )

            elif self.animation_type == AnimationType.SCALE_UP:
                # Scale up from zero
                yield AnimationFrame(
                    tile_image=tile_image,
                    x=target_x,
                    y=target_y,
                    opacity=1.0,
                    scale=eased,
                    rotation=0.0,
                )

            elif self.animation_type == AnimationType.ROTATE_IN:
                # Rotate in
                rotation = (1 - eased) * 180
                yield AnimationFrame(
                    tile_image=tile_image,
                    x=target_x,
                    y=target_y,
                    opacity=eased,
                    scale=eased,
                    rotation=rotation,
                )

    def apply_animation_frame(
        self, canvas: np.ndarray, anim_frame: AnimationFrame, tile_size: int
    ) -> np.ndarray:
        """
        Apply animation frame onto canvas.

        Args:
            canvas: Target canvas (BGR)
            anim_frame: Animation frame data
            tile_size: Tile size

        Returns:
            Updated canvas
        """
        result = canvas.copy()
        self.draw_animation_frame(result, anim_frame, tile_size)
        return result

    def draw_animation_frame(
        self, result: np.ndarray, anim_frame: AnimationFrame, tile_size: int
    ) -> None:
        """Same as apply_animation_frame, but draws directly onto the given canvas."""
        tile = anim_frame.tile_image

        # Apply scale
        if anim_frame.scale != 1.0:
            new_size = max(1, int(tile_size * anim_frame.scale))
            tile = cv2.resize(tile, (new_size, new_size))

            # Adjust position to center
            offset = (tile_size - new_size) // 2
            x = anim_frame.x + offset
            y = anim_frame.y + offset
        else:
            x = anim_frame.x
            y = anim_frame.y
            new_size = tile_size

        # Apply rotation
        if anim_frame.rotation != 0:
            center = (new_size // 2, new_size // 2)
            matrix = cv2.getRotationMatrix2D(center, anim_frame.rotation, 1.0)
            tile = cv2.warpAffine(tile, matrix, (new_size, new_size))

        # Check boundaries
        h, w = result.shape[:2]
        if x < 0 or y < 0 or x + new_size > w or y + new_size > h:
            # Out of bounds, crop
            src_x1 = max(0, -x)
            src_y1 = max(0, -y)
            src_x2 = min(new_size, w - x)
            src_y2 = min(new_size, h - y)

            dst_x1 = max(0, x)
            dst_y1 = max(0, y)
            dst_x2 = min(w, x + new_size)
            dst_y2 = min(h, y + new_size)

            if src_x2 > src_x1 and src_y2 > src_y1:
                tile_crop = tile[src_y1:src_y2, src_x1:src_x2]

                if anim_frame.opacity < 1.0:
                    result[dst_y1:dst_y2, dst_x1:dst_x2] = cv2.addWeighted(
                        result[dst_y1:dst_y2, dst_x1:dst_x2],
                        1 - anim_frame.opacity,
                        tile_crop,
                        anim_frame.opacity,
                        0,
                    )
                else:
                    result[dst_y1:dst_y2, dst_x1:dst_x2] = tile_crop
        else:
            # Normal placement
            if anim_frame.opacity < 1.0:
                result[y : y + new_size, x : x + new_size] = cv2.addWeighted(
                    result[y : y + new_size, x : x + new_size],
                    1 - anim_frame.opacity,
                    tile,
                    anim_frame.opacity,
                    0,
                )
            else:
                result[y : y + new_size, x : x + new_size] = tile
