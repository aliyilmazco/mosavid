"""
Component Loader - Loads and caches the image pool
"""

import logging
import os
from multiprocessing.dummy import Pool as ThreadPool
from typing import Optional

import cv2
import numpy as np

from mosavid.core.images import read_image

logger = logging.getLogger(__name__)

IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp")


class ComponentLoader:
    """Loads component images to be used for the mosaic."""

    def __init__(self, pool_path: str, tile_size: int, cache_enabled: bool = True):
        """
        Args:
            pool_path: Directory containing the component images
            tile_size: Pixel size of each tile
            cache_enabled: Whether to use caching
        """
        self.pool_path = pool_path
        self.tile_size = tile_size
        self.cache_enabled = cache_enabled

        self._images: Optional[list[np.ndarray]] = None
        self._avg_colors: Optional[np.ndarray] = None
        self._loaded = False

    def _process_single_image(
        self, image_path: str
    ) -> tuple[Optional[np.ndarray], Optional[np.ndarray]]:
        """Process a single image."""
        try:
            image = read_image(image_path)
            if image is None:
                logger.debug(f"Skipping image: {image_path}")
                return None, None
            height, width = image.shape[:2]
            side = min(height, width)
            top, left = (height - side) // 2, (width - side) // 2
            image = image[top : top + side, left : left + side]
            shrinking = self.tile_size < side
            image = cv2.resize(
                image,
                (self.tile_size, self.tile_size),
                interpolation=cv2.INTER_AREA if shrinking else cv2.INTER_LINEAR,
            )
            avg_color = np.mean(image, axis=(0, 1))
            return image, avg_color
        except (OSError, cv2.error):
            logger.debug(f"Skipping image: {image_path}")
            return None, None

    def load_components(self) -> tuple[list[np.ndarray], np.ndarray]:
        """
        Load all component images and calculate their average colors.

        Returns:
            (images_list, avg_colors_array) tuple
        """
        if self._loaded and self.cache_enabled:
            return self._images, self._avg_colors

        if not os.path.isdir(self.pool_path):
            raise ValueError(f"Pool directory does not exist: '{self.pool_path}'")

        image_paths = [
            os.path.join(self.pool_path, name)
            for name in sorted(os.listdir(self.pool_path))
            if name.lower().endswith(IMAGE_EXTENSIONS) and not name.startswith(".")
        ]

        if not image_paths:
            raise ValueError(f"No images found in directory '{self.pool_path}'.")

        # Parallel loading
        with ThreadPool() as pool:
            results = pool.map(self._process_single_image, image_paths)

        # Filter valid results
        valid_results = [(img, color) for img, color in results if img is not None]

        if not valid_results:
            raise ValueError(
                f"No valid images could be loaded from '{self.pool_path}'. "
                f"Attempted {len(image_paths)} file(s). Check for corrupted or unsupported formats."
            )

        images, avg_colors = zip(*valid_results, strict=True)

        self._images = list(images)
        self._avg_colors = np.array(avg_colors)
        self._loaded = True

        return self._images, self._avg_colors

    def get_component_by_index(self, idx: int) -> np.ndarray:
        """Get a component image by index."""
        if not self._loaded:
            self.load_components()
        return self._images[idx]

    @property
    def component_count(self) -> int:
        """Total number of components."""
        if not self._loaded:
            self.load_components()
        return len(self._images)

    @property
    def avg_colors(self) -> np.ndarray:
        """Average colors array."""
        if not self._loaded:
            self.load_components()
        return self._avg_colors

    def clear_cache(self) -> None:
        """Clear the cache."""
        self._images = None
        self._avg_colors = None
        self._loaded = False
