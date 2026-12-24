"""
Tile Matcher - Color matching algorithms
"""

import numpy as np


class TileMatcher:
    """Matches tile colors with component colors."""

    def __init__(self, avg_colors: np.ndarray, algorithm: str = "euclidean"):
        """
        Args:
            avg_colors: Average colors of component images (N, 3)
            algorithm: Matching algorithm ('euclidean', 'manhattan')
        """
        self.avg_colors = avg_colors
        self.algorithm = algorithm

        if algorithm not in ("euclidean", "manhattan"):
            raise ValueError(f"Unknown algorithm: {algorithm!r}. Use 'euclidean' or 'manhattan'.")

        # Pre-compile distance function to avoid if/elif on every tile
        if algorithm == "manhattan":
            self._distances = lambda c: np.sum(np.abs(self.avg_colors - c), axis=1)
            self._single_dist = lambda c, i: float(np.sum(np.abs(self.avg_colors[i] - c)))
        else:
            self._distances = lambda c: np.linalg.norm(self.avg_colors - c, axis=1)
            self._single_dist = lambda c, i: float(np.linalg.norm(self.avg_colors[i] - c))

    def find_best_match(self, tile_color: np.ndarray) -> int:
        """
        Find the index of the best matching component for the given tile color.

        Args:
            tile_color: Average color of the tile (3,)

        Returns:
            Index of the closest component
        """
        return int(np.argmin(self._distances(tile_color)))

    def find_best_matches(self, tile_colors: np.ndarray) -> np.ndarray:
        """
        Find the best matching components for many tile colors at once.

        Args:
            tile_colors: Average tile colors (M, 3)

        Returns:
            Indices of the closest components (M,)
        """
        result = np.empty(len(tile_colors), dtype=np.intp)
        for start in range(0, len(tile_colors), 4096):  # Bounds the memory use
            chunk = tile_colors[start : start + 4096]
            difference = chunk[:, None, :] - self.avg_colors[None, :, :]
            if self.algorithm == "manhattan":
                distances = np.abs(difference).sum(axis=2)
            else:
                distances = np.einsum("ijk,ijk->ij", difference, difference)
            result[start : start + 4096] = distances.argmin(axis=1)
        return result

    def find_top_k_matches(self, tile_color: np.ndarray, k: int = 5) -> list[int]:
        """
        Find the top k closest components (for variety).

        Args:
            tile_color: Average color of the tile
            k: Number of results to return

        Returns:
            List of indices of the top k closest components
        """
        indices = np.argsort(self._distances(tile_color))[:k]
        return indices.tolist()

    def get_distance(self, tile_color: np.ndarray, component_idx: int) -> float:
        """Calculate the distance to a specific component."""
        return self._single_dist(tile_color, component_idx)
