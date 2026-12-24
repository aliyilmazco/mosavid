"""
Aspect Ratio Handler - Image adjustment for 16:9 and other ratios
"""

from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np


@dataclass
class AspectRatioConfig:
    """Aspect ratio configuration."""

    target_ratio: tuple[int, int] = (16, 9)  # Target ratio
    fill_mode: str = "edge_extend"  # 'edge_extend', 'blur', 'color'
    blur_strength: int = 51  # For blur mode
    fill_color: tuple[int, int, int] = (30, 30, 30)  # For color mode


class AspectRatioHandler:
    """Image aspect ratio processor."""

    def __init__(self, config: Optional[AspectRatioConfig] = None):
        self.config = config or AspectRatioConfig()

    def calculate_canvas_size(
        self, image_width: int, image_height: int, stride: int = 10
    ) -> tuple[int, int, int, int, int, int]:
        """
        Calculate the canvas size and image position for the target ratio.

        The image is scaled to fit within the canvas while preserving aspect ratio.

        Args:
            image_width: Original image width
            image_height: Original image height
            stride: Tile size

        Returns:
            (canvas_width, canvas_height, scaled_width, scaled_height, offset_x, offset_y)
        """
        if image_width <= 0 or image_height <= 0:
            raise ValueError(f"Image dimensions must be positive, got {image_width}x{image_height}")

        target_w, target_h = self.config.target_ratio
        target_aspect = target_w / target_h
        image_aspect = image_width / image_height

        # Determine canvas size based on image dimensions
        if image_aspect > target_aspect:
            # Image is wider - width is the base
            canvas_width = image_width
            canvas_height = int(image_width / target_aspect)
        else:
            # Image is taller - height is the base
            canvas_height = image_height
            canvas_width = int(image_height * target_aspect)

        # Round to stride
        canvas_width = ((canvas_width + stride - 1) // stride) * stride
        canvas_height = ((canvas_height + stride - 1) // stride) * stride

        # Aspect ratio correction
        current_ratio = canvas_width / canvas_height
        if abs(current_ratio - target_aspect) > 0.01:
            if current_ratio > target_aspect:
                canvas_height = int(canvas_width / target_aspect)
                canvas_height = ((canvas_height + stride - 1) // stride) * stride
            else:
                canvas_width = int(canvas_height * target_aspect)
                canvas_width = ((canvas_width + stride - 1) // stride) * stride

        # Fit image to canvas (preserving aspect ratio)
        scale_w = canvas_width / image_width
        scale_h = canvas_height / image_height
        scale = min(scale_w, scale_h)

        scaled_width = int(image_width * scale)
        scaled_height = int(image_height * scale)

        # Align to stride
        scaled_width = (scaled_width // stride) * stride
        scaled_height = (scaled_height // stride) * stride

        # Minimum size check
        scaled_width = max(scaled_width, stride)
        scaled_height = max(scaled_height, stride)

        # Calculate offset - center the image
        offset_x = (canvas_width - scaled_width) // 2
        offset_y = (canvas_height - scaled_height) // 2

        # Align offsets to stride
        offset_x = (offset_x // stride) * stride
        offset_y = (offset_y // stride) * stride

        return (canvas_width, canvas_height, scaled_width, scaled_height, offset_x, offset_y)

    def apply_aspect_ratio(self, image: np.ndarray, stride: int = 10) -> np.ndarray:
        """
        Apply the target aspect ratio to the image.

        Args:
            image: Input image (BGR)
            stride: Tile size

        Returns:
            Image with the aspect ratio applied
        """
        h, w = image.shape[:2]
        canvas_w, canvas_h, scaled_w, scaled_h, offset_x, offset_y = self.calculate_canvas_size(
            w, h, stride
        )

        # Scale the image
        if scaled_w != w or scaled_h != h:
            scaled_image = cv2.resize(image, (scaled_w, scaled_h), interpolation=cv2.INTER_LANCZOS4)
        else:
            scaled_image = image

        # Already the correct size
        if canvas_w == scaled_w and canvas_h == scaled_h:
            return scaled_image

        # Process according to fill mode
        if self.config.fill_mode == "edge_extend":
            return self._fill_edge_extend(scaled_image, canvas_w, canvas_h, offset_x, offset_y)
        elif self.config.fill_mode == "blur":
            return self._fill_blur(scaled_image, canvas_w, canvas_h, offset_x, offset_y)
        elif self.config.fill_mode == "color":
            return self._fill_color(scaled_image, canvas_w, canvas_h, offset_x, offset_y)
        else:
            return self._fill_edge_extend(scaled_image, canvas_w, canvas_h, offset_x, offset_y)

    def _fill_edge_extend(
        self, image: np.ndarray, canvas_w: int, canvas_h: int, offset_x: int, offset_y: int
    ) -> np.ndarray:
        """Fill empty areas by extending edge colors."""
        h, w = image.shape[:2]

        # Create canvas
        canvas = np.zeros((canvas_h, canvas_w, 3), dtype=np.uint8)

        # Place the image in the center
        end_y = min(offset_y + h, canvas_h)
        end_x = min(offset_x + w, canvas_w)
        img_end_y = end_y - offset_y
        img_end_x = end_x - offset_x

        canvas[offset_y:end_y, offset_x:end_x] = image[:img_end_y, :img_end_x]

        # Left edge extension
        if offset_x > 0:
            left_edge = image[:, 0:1]  # First column (h, 1, 3)
            left_fill = np.tile(left_edge, (1, offset_x, 1))  # (h, offset_x, 3)
            canvas[offset_y : offset_y + h, 0:offset_x] = left_fill

        # Right edge extension
        right_start = offset_x + w
        if right_start < canvas_w:
            right_space = canvas_w - right_start
            right_edge = image[:, -1:]  # Last column (h, 1, 3)
            right_fill = np.tile(right_edge, (1, right_space, 1))  # (h, right_space, 3)
            canvas[offset_y : offset_y + h, right_start:canvas_w] = right_fill

        # Top edge extension
        if offset_y > 0:
            # Get the existing canvas row (including left and right extensions)
            top_row = canvas[offset_y : offset_y + 1, :, :]  # (1, canvas_w, 3)
            top_fill = np.tile(top_row, (offset_y, 1, 1))  # (offset_y, canvas_w, 3)
            canvas[0:offset_y, :, :] = top_fill

        # Bottom edge extension
        bottom_start = offset_y + h
        if bottom_start < canvas_h:
            bottom_space = canvas_h - bottom_start
            # Get the existing canvas row (including left and right extensions)
            bottom_row = canvas[bottom_start - 1 : bottom_start, :, :]  # (1, canvas_w, 3)
            bottom_fill = np.tile(bottom_row, (bottom_space, 1, 1))  # (bottom_space, canvas_w, 3)
            canvas[bottom_start:canvas_h, :, :] = bottom_fill

        return canvas

    def _fill_blur(
        self, image: np.ndarray, canvas_w: int, canvas_h: int, offset_x: int, offset_y: int
    ) -> np.ndarray:
        """Fill empty areas with a blurred background."""
        h, w = image.shape[:2]

        # First fill using edge extend
        canvas = self._fill_edge_extend(image, canvas_w, canvas_h, offset_x, offset_y)

        # Blur the background (areas outside the image)
        blurred = cv2.GaussianBlur(
            canvas, (self.config.blur_strength, self.config.blur_strength), 0
        )

        # Place the original image back on top
        end_y = min(offset_y + h, canvas_h)
        end_x = min(offset_x + w, canvas_w)
        img_end_y = end_y - offset_y
        img_end_x = end_x - offset_x

        blurred[offset_y:end_y, offset_x:end_x] = image[:img_end_y, :img_end_x]

        return blurred

    def _fill_color(
        self, image: np.ndarray, canvas_w: int, canvas_h: int, offset_x: int, offset_y: int
    ) -> np.ndarray:
        """Fill empty areas with a solid color."""
        h, w = image.shape[:2]

        # Create canvas
        canvas = np.zeros((canvas_h, canvas_w, 3), dtype=np.uint8)
        canvas[:] = self.config.fill_color

        # Place the image
        end_y = min(offset_y + h, canvas_h)
        end_x = min(offset_x + w, canvas_w)
        img_end_y = end_y - offset_y
        img_end_x = end_x - offset_x

        canvas[offset_y:end_y, offset_x:end_x] = image[:img_end_y, :img_end_x]

        return canvas

    def get_image_bounds(
        self, image_width: int, image_height: int, stride: int = 10
    ) -> tuple[int, int, int, int]:
        """
        Return the bounds of the original image within the canvas.

        Returns:
            (x1, y1, x2, y2) - Top-left and bottom-right corners
        """
        canvas_w, canvas_h, scaled_w, scaled_h, offset_x, offset_y = self.calculate_canvas_size(
            image_width, image_height, stride
        )

        return (offset_x, offset_y, offset_x + scaled_w, offset_y + scaled_h)
