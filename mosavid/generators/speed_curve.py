"""
Speed Curve - Bell-curve speed modulation for tile placement pacing.
"""

import math
from dataclasses import dataclass

import numpy as np


@dataclass
class SpeedCurve:
    """Bell-curve speed modulation for tile placement.

    Uses sin(pi * t) to produce a speed profile that starts slow,
    peaks in the middle, and slows down at the end. Normalized to
    preserve total video duration.
    """

    min_factor: float = 0.15
    enabled: bool = True

    def get_speed_multiplier(self, progress: float) -> float:
        """Raw speed multiplier at a given progress.

        Args:
            progress: 0.0 to 1.0 through the tile sequence.

        Returns:
            Speed multiplier in [min_factor, 1.0].
        """
        if not self.enabled:
            return 1.0
        t = max(0.0, min(1.0, progress))
        return self.min_factor + (1.0 - self.min_factor) * math.sin(math.pi * t)

    def start_frames(self, total_tiles: int, frames_per_tile: float) -> np.ndarray:
        """Frame number at which every tile starts, without changing the total duration.

        Args:
            total_tiles: Number of tiles in the mosaic.
            frames_per_tile: Frames per tile at uniform speed. Below 1 means that
                several tiles start on the same frame.

        Returns:
            Ascending start frame per tile, the first one is 0.
        """
        if total_tiles == 0:
            return np.zeros(0)
        progress = (np.arange(total_tiles) + 0.5) / total_tiles
        weights = np.array([1.0 / self.get_speed_multiplier(p) for p in progress])
        weights *= frames_per_tile * total_tiles / weights.sum()
        return np.concatenate([[0.0], np.cumsum(weights)[:-1]])
