"""
Mosaic Engine - Main mosaic generation engine
Tile-by-tile placement using the generator pattern
"""

from __future__ import annotations

import random
from collections.abc import Callable, Generator
from dataclasses import dataclass
from itertools import product

import cv2
import numpy as np

from .component_loader import ComponentLoader
from .tile_matcher import TileMatcher


@dataclass
class TilePlacement:
    """Represents a single tile placement event."""

    x: int  # Tile x position (pixels)
    y: int  # Tile y position (pixels)
    grid_x: int  # Grid x coordinate
    grid_y: int  # Grid y coordinate
    tile_index: int  # Component index
    component_image: np.ndarray  # Image to be placed
    original_color: np.ndarray  # Original tile color
    progress: float  # Progress (0.0 - 1.0)
    tile_number: int  # Current tile number
    total_tiles: int  # Total number of tiles


class MosaicEngine:
    """Main mosaic generation engine."""

    def __init__(
        self,
        input_image: np.ndarray,
        component_loader: ComponentLoader,
        tile_matcher: TileMatcher,
        stride: int = 10,
    ):
        """
        Args:
            input_image: Input image (BGR)
            component_loader: Component loader
            tile_matcher: Color matcher
            stride: Tile size (pixels)
        """
        self.input_image = input_image
        self.component_loader = component_loader
        self.tile_matcher = tile_matcher
        self.stride = stride
        self._component_stack: np.ndarray | None = None

        self.height, self.width = input_image.shape[:2]
        self.tiles_x = self.width // stride
        self.tiles_y = self.height // stride
        self._total_tiles = self.tiles_x * self.tiles_y

        if self._total_tiles == 0:
            raise ValueError(
                f"Stride ({stride}) is too large for image dimensions "
                f"({input_image.shape[1]}x{input_image.shape[0]}). "
                f"Use a smaller stride value."
            )

    @property
    def total_tiles(self) -> int:
        """Total number of tiles."""
        return self._total_tiles

    @property
    def grid_dimensions(self) -> tuple[int, int]:
        """Grid dimensions (tiles_x, tiles_y)."""
        return (self.tiles_x, self.tiles_y)

    @property
    def output_dimensions(self) -> tuple[int, int]:
        """Output dimensions (width, height)."""
        return (self.tiles_x * self.stride, self.tiles_y * self.stride)

    def _get_placement_order(self, order: str) -> list[tuple[int, int]]:
        """Determine the placement order."""
        all_positions = list(product(range(self.tiles_x), range(self.tiles_y)))

        if order == "row_by_row":
            # Row by row (left to right, top to bottom)
            return sorted(all_positions, key=lambda p: (p[1], p[0]))

        elif order == "column_by_column":
            # Column by column
            return sorted(all_positions, key=lambda p: (p[0], p[1]))

        elif order == "random":
            # Random
            random.shuffle(all_positions)
            return all_positions

        elif order == "spiral":
            # Spiral (outside to inside)
            return self._spiral_order()

        elif order == "center_out":
            # Center outward
            center_x, center_y = self.tiles_x // 2, self.tiles_y // 2
            return sorted(
                all_positions, key=lambda p: (p[0] - center_x) ** 2 + (p[1] - center_y) ** 2
            )

        elif order == "diagonal":
            # Diagonal
            return sorted(all_positions, key=lambda p: p[0] + p[1])

        else:
            return all_positions

    def _spiral_order(self) -> list[tuple[int, int]]:
        """Generate spiral ordering."""
        result = []
        left, right = 0, self.tiles_x - 1
        top, bottom = 0, self.tiles_y - 1

        while left <= right and top <= bottom:
            # Top row
            for x in range(left, right + 1):
                result.append((x, top))
            top += 1

            # Right column
            for y in range(top, bottom + 1):
                result.append((right, y))
            right -= 1

            # Bottom row
            if top <= bottom:
                for x in range(right, left - 1, -1):
                    result.append((x, bottom))
                bottom -= 1

            # Left column
            if left <= right:
                for y in range(bottom, top - 1, -1):
                    result.append((left, y))
                left += 1

        return result

    def generate_placement_sequence(
        self, order: str = "row_by_row"
    ) -> Generator[TilePlacement, None, None]:
        """
        Yield tile placements in order.

        Args:
            order: Placement order
                   ('row_by_row', 'column_by_column', 'random',
                    'spiral', 'center_out', 'diagonal')

        Yields:
            TilePlacement objects
        """
        placements = self._get_placement_order(order)

        for idx, (grid_x, grid_y) in enumerate(placements):
            # Get the tile region
            x = grid_x * self.stride
            y = grid_y * self.stride

            partial = self.input_image[y : y + self.stride, x : x + self.stride]

            # Calculate average color
            avg_color = np.mean(partial, axis=(0, 1))

            # Find the best match
            component_idx = self.tile_matcher.find_best_match(avg_color)
            component_image = self.component_loader.get_component_by_index(component_idx)

            yield TilePlacement(
                x=x,
                y=y,
                grid_x=grid_x,
                grid_y=grid_y,
                tile_index=component_idx,
                component_image=component_image,
                original_color=avg_color,
                progress=(idx + 1) / self._total_tiles,
                tile_number=idx + 1,
                total_tiles=self._total_tiles,
            )

    def generate_mosaic(self) -> np.ndarray:
        """
        Generate the completed mosaic (for backward compatibility).

        Returns:
            Mosaic image (BGR)
        """
        output_w, output_h = self.output_dimensions
        result = np.zeros((output_h, output_w, 3), dtype=np.uint8)

        for placement in self.generate_placement_sequence():
            result[
                placement.y : placement.y + self.stride, placement.x : placement.x + self.stride
            ] = placement.component_image

        return result

    def mosaic_from_frame(self, frame: np.ndarray) -> np.ndarray:
        """
        Build the mosaic of another image with the same size, in one step.

        Much faster than placing tile by tile, which matters for video input.
        """
        output_w, output_h = self.output_dimensions
        # Shrinking by a whole factor with INTER_AREA is the exact mean of every tile.
        colors = cv2.resize(
            frame[:output_h, :output_w].astype(np.float32),
            (self.tiles_x, self.tiles_y),
            interpolation=cv2.INTER_AREA,
        )
        indices = self.tile_matcher.find_best_matches(colors.reshape(-1, 3))
        if self._component_stack is None:
            self._component_stack = np.stack(self.component_loader.load_components()[0])
        tiles = self._component_stack[indices].reshape(
            self.tiles_y, self.tiles_x, self.stride, self.stride, 3
        )
        return tiles.swapaxes(1, 2).reshape(output_h, output_w, 3)

    def generate_mosaic_with_callback(
        self, callback: Callable[[TilePlacement, np.ndarray], None], order: str = "row_by_row"
    ) -> np.ndarray:
        """
        Generate mosaic with a callback invoked on each tile placement.

        Args:
            callback: Function to call for each placement
            order: Placement order

        Returns:
            Mosaic image
        """
        output_w, output_h = self.output_dimensions
        result = np.zeros((output_h, output_w, 3), dtype=np.uint8)

        for placement in self.generate_placement_sequence(order):
            result[
                placement.y : placement.y + self.stride, placement.x : placement.x + self.stride
            ] = placement.component_image

            callback(placement, result)

        return result
