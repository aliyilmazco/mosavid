"""
Speed Curve - Bell-curve speed modulation for tile placement pacing.
"""

import math
from dataclasses import dataclass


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

    def compute_frames_per_tile(
        self, total_tiles: int, base_frames_per_tile: float, animation_frames: int = 0
    ) -> list[float]:
        """Precompute frames_per_tile for every tile, normalized to preserve total duration.

        Args:
            total_tiles: Number of tiles in the mosaic.
            base_frames_per_tile: Constant frames_per_tile at uniform speed.
            animation_frames: Animation frame count (minimum per tile).

        Returns:
            List of frames_per_tile values (one per tile).
        """
        if not self.enabled or total_tiles == 0:
            return [base_frames_per_tile] * total_tiles

        # Compute raw inverse-speed (time weight) for each tile
        raw_weights = []
        for i in range(total_tiles):
            progress = (i + 0.5) / total_tiles
            speed = self.get_speed_multiplier(progress)
            raw_weights.append(1.0 / speed)

        # Normalize so total frames matches constant-speed total
        target_total = base_frames_per_tile * total_tiles
        raw_sum = sum(raw_weights)
        scale = target_total / raw_sum

        # Compute per-tile frame counts, clamped to minimum
        min_frames = max(1.0, float(animation_frames))
        return [max(min_frames, w * scale) for w in raw_weights]
