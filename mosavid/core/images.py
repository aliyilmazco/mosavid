"""
Images - Reading and writing image files

OpenCV cannot open paths with letters such as "ş" on Windows, so the bytes go through NumPy.
"""

from __future__ import annotations

import os

import cv2
import numpy as np


def read_image(path: str) -> np.ndarray | None:
    """Read an image as BGR, None if the file is not an image."""
    data = np.fromfile(path, dtype=np.uint8)
    return cv2.imdecode(data, cv2.IMREAD_COLOR) if data.size else None


def write_image(path: str, image: np.ndarray) -> None:
    """Write a BGR image. The extension decides the format."""
    written, data = cv2.imencode(os.path.splitext(path)[1], image)
    if not written:
        raise OSError(f"Failed to write image: {path}")
    data.tofile(path)
