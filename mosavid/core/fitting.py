"""
Fitting - Bring images and frames to the video dimensions without distorting them
"""

import cv2
import numpy as np

BACKGROUND = (16, 16, 16)

# A mosaic is a whole number of tiles, so its aspect ratio can be slightly off the target.
STRETCH_TOLERANCE = 0.02


def content_box(
    source_width: int, source_height: int, width: int, height: int
) -> tuple[int, int, int, int]:
    """Largest centered (x, y, width, height) box that keeps the source aspect ratio."""
    ratio = (source_width / source_height) / (width / height)
    if abs(ratio - 1) <= STRETCH_TOLERANCE:
        return (0, 0, width, height)
    scale = min(width / source_width, height / source_height)
    box_width = max(1, round(source_width * scale))
    box_height = max(1, round(source_height * scale))
    return ((width - box_width) // 2, (height - box_height) // 2, box_width, box_height)


def fit_frame(frame: np.ndarray, width: int, height: int) -> np.ndarray:
    """Scale a frame to the given size, adding dark bars where the aspect ratio differs."""
    source_height, source_width = frame.shape[:2]
    if (source_width, source_height) == (width, height):
        return frame
    if 0 <= source_width - width <= 1 and 0 <= source_height - height <= 1:
        return frame[:height, :width]  # Only an odd edge pixel to drop

    x, y, box_width, box_height = content_box(source_width, source_height, width, height)
    shrinking = box_width < source_width
    interpolation = cv2.INTER_AREA if shrinking else cv2.INTER_CUBIC
    scaled = cv2.resize(frame, (box_width, box_height), interpolation=interpolation)
    if (box_width, box_height) == (width, height):
        return scaled

    result = np.full((height, width, 3), BACKGROUND, dtype=np.uint8)
    result[y : y + box_height, x : x + box_width] = scaled
    return result


def crop_to_aspect(image: np.ndarray, width: int, height: int, stride: int) -> np.ndarray:
    """Crop the center of an image to an aspect ratio and align it to whole tiles."""
    image_height, image_width = image.shape[:2]
    aspect = width / height

    if image_width / image_height > aspect:
        crop_width, crop_height = max(1, round(image_height * aspect)), image_height
    else:
        crop_width, crop_height = image_width, max(1, round(image_width / aspect))

    x = (image_width - crop_width) // 2
    y = (image_height - crop_height) // 2
    crop = image[y : y + crop_height, x : x + crop_width]

    # Whole tiles rarely match the ratio exactly: drop up to 10% of them for a better match
    longer = max(crop_width, crop_height)
    ratio = max(aspect, 1 / aspect)
    most = max(1, round(longer / stride))
    counts = [(n, max(1, round(n / ratio))) for n in range(most, max(0, int(most * 0.9) - 1), -1)]
    long_side, short_side = min(counts, key=lambda pair: abs(pair[0] / pair[1] / ratio - 1))
    tiles_x, tiles_y = (long_side, short_side) if aspect >= 1 else (short_side, long_side)

    size = (tiles_x * stride, tiles_y * stride)
    if size == (crop_width, crop_height):
        return crop
    return cv2.resize(crop, size, interpolation=cv2.INTER_AREA)
