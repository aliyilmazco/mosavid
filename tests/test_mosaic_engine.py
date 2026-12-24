"""
Tests for core.mosaic_engine.MosaicEngine
"""

import numpy as np
import pytest

from mosavid.core.mosaic_engine import MosaicEngine, TilePlacement

# All tests in this file use the ``sample_engine`` fixture from conftest.py,
# which is built from a 100x100 image with stride=10 (10x10 grid = 100 tiles).


# ---------------------------------------------------------------------------
# Basic properties
# ---------------------------------------------------------------------------


class TestEngineProperties:
    def test_total_tiles(self, sample_engine):
        """100x100 image with stride 10 should have 10*10 = 100 tiles."""
        assert sample_engine.total_tiles == 100

    def test_grid_dimensions(self, sample_engine):
        assert sample_engine.grid_dimensions == (10, 10)

    def test_output_dimensions(self, sample_engine):
        """Output should be tiles_x * stride, tiles_y * stride."""
        assert sample_engine.output_dimensions == (100, 100)

    def test_non_square_image(self, sample_components_dir):
        """An image with dimensions that are not exact multiples of stride."""
        from mosavid.core.component_loader import ComponentLoader
        from mosavid.core.tile_matcher import TileMatcher

        img = np.zeros((95, 105, 3), dtype=np.uint8)
        loader = ComponentLoader(sample_components_dir, tile_size=10)
        loader.load_components()
        matcher = TileMatcher(loader.avg_colors)
        engine = MosaicEngine(img, loader, matcher, stride=10)

        # 105 // 10 = 10, 95 // 10 = 9 → 90 tiles
        assert engine.tiles_x == 10
        assert engine.tiles_y == 9
        assert engine.total_tiles == 90


# ---------------------------------------------------------------------------
# Placement sequence
# ---------------------------------------------------------------------------


class TestPlacementSequence:
    def test_placement_count(self, sample_engine):
        """The generator should yield exactly total_tiles placements."""
        placements = list(sample_engine.generate_placement_sequence("row_by_row"))
        assert len(placements) == sample_engine.total_tiles

    def test_placement_progress_first(self, sample_engine):
        """First placement progress should be near 0 (specifically 1/total)."""
        first = next(sample_engine.generate_placement_sequence("row_by_row"))
        expected = 1.0 / sample_engine.total_tiles
        assert first.progress == pytest.approx(expected)

    def test_placement_progress_last(self, sample_engine):
        """Last placement progress should be exactly 1.0."""
        placements = list(sample_engine.generate_placement_sequence("row_by_row"))
        assert placements[-1].progress == pytest.approx(1.0)

    def test_placement_yields_tile_placement_objects(self, sample_engine):
        first = next(sample_engine.generate_placement_sequence())
        assert isinstance(first, TilePlacement)

    def test_placement_has_component_image(self, sample_engine):
        first = next(sample_engine.generate_placement_sequence())
        assert first.component_image is not None
        assert first.component_image.shape == (10, 10, 3)

    def test_tile_number_sequential(self, sample_engine):
        placements = list(sample_engine.generate_placement_sequence("row_by_row"))
        for i, p in enumerate(placements):
            assert p.tile_number == i + 1

    def test_total_tiles_field(self, sample_engine):
        first = next(sample_engine.generate_placement_sequence())
        assert first.total_tiles == sample_engine.total_tiles


# ---------------------------------------------------------------------------
# All placement orders produce the same count
# ---------------------------------------------------------------------------


class TestAllPlacementOrders:
    @pytest.mark.parametrize(
        "order",
        [
            "row_by_row",
            "column_by_column",
            "random",
            "spiral",
            "center_out",
            "diagonal",
        ],
    )
    def test_order_produces_correct_count(self, sample_engine, order):
        placements = list(sample_engine.generate_placement_sequence(order))
        assert len(placements) == sample_engine.total_tiles

    @pytest.mark.parametrize(
        "order",
        [
            "row_by_row",
            "column_by_column",
            "random",
            "spiral",
            "center_out",
            "diagonal",
        ],
    )
    def test_all_positions_covered(self, sample_engine, order):
        """Every order must visit every grid cell exactly once."""
        placements = list(sample_engine.generate_placement_sequence(order))
        positions = {(p.grid_x, p.grid_y) for p in placements}
        assert len(positions) == sample_engine.total_tiles

    def test_row_by_row_order_is_sorted(self, sample_engine):
        """row_by_row should go left-to-right, top-to-bottom."""
        placements = list(sample_engine.generate_placement_sequence("row_by_row"))
        for i in range(1, len(placements)):
            prev = placements[i - 1]
            curr = placements[i]
            assert (prev.grid_y, prev.grid_x) <= (curr.grid_y, curr.grid_x)


# ---------------------------------------------------------------------------
# generate_mosaic
# ---------------------------------------------------------------------------


class TestGenerateMosaic:
    def test_shape(self, sample_engine):
        result = sample_engine.generate_mosaic()
        w, h = sample_engine.output_dimensions
        assert result.shape == (h, w, 3)

    def test_not_all_black(self, sample_engine):
        """The mosaic should have non-zero pixels from the component images."""
        result = sample_engine.generate_mosaic()
        assert np.any(result > 0)

    def test_dtype(self, sample_engine):
        result = sample_engine.generate_mosaic()
        assert result.dtype == np.uint8


# ---------------------------------------------------------------------------
# generate_mosaic_with_callback
# ---------------------------------------------------------------------------


class TestGenerateMosaicWithCallback:
    def test_callback_invoked_for_each_tile(self, sample_engine):
        count = [0]

        def callback(placement, canvas):
            count[0] += 1

        sample_engine.generate_mosaic_with_callback(callback, order="row_by_row")
        assert count[0] == sample_engine.total_tiles

    def test_callback_receives_placement_and_canvas(self, sample_engine):
        received = []

        def callback(placement, canvas):
            received.append((type(placement).__name__, canvas.shape))

        sample_engine.generate_mosaic_with_callback(callback, order="row_by_row")
        assert all(name == "TilePlacement" for name, _ in received)
        assert all(shape == (100, 100, 3) for _, shape in received)


# ---------------------------------------------------------------------------
# Stride validation
# ---------------------------------------------------------------------------


class TestStrideValidation:
    def test_stride_larger_than_image_raises(self, sample_components_dir):
        from mosavid.core.component_loader import ComponentLoader
        from mosavid.core.tile_matcher import TileMatcher

        small_image = np.zeros((50, 50, 3), dtype=np.uint8)
        loader = ComponentLoader(str(sample_components_dir), 200)
        loader.load_components()
        matcher = TileMatcher(loader.avg_colors)

        with pytest.raises(ValueError, match="too large"):
            MosaicEngine(small_image, loader, matcher, stride=200)
