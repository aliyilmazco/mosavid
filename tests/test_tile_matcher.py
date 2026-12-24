"""
Tests for core.tile_matcher.TileMatcher
"""

import numpy as np
import pytest

from mosavid.core.tile_matcher import TileMatcher

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_matcher(algorithm="euclidean"):
    """Build a TileMatcher with red, green, blue average colors."""
    avg_colors = np.array(
        [
            [0, 0, 255],  # index 0 – red (BGR)
            [0, 255, 0],  # index 1 – green
            [255, 0, 0],  # index 2 – blue
        ],
        dtype=np.float64,
    )
    return TileMatcher(avg_colors, algorithm=algorithm)


# ---------------------------------------------------------------------------
# Euclidean (default)
# ---------------------------------------------------------------------------


class TestFindBestMatchEuclidean:
    def test_exact_red(self):
        matcher = _make_matcher()
        idx = matcher.find_best_match(np.array([0, 0, 255], dtype=np.float64))
        assert idx == 0

    def test_exact_green(self):
        matcher = _make_matcher()
        idx = matcher.find_best_match(np.array([0, 255, 0], dtype=np.float64))
        assert idx == 1

    def test_exact_blue(self):
        matcher = _make_matcher()
        idx = matcher.find_best_match(np.array([255, 0, 0], dtype=np.float64))
        assert idx == 2

    def test_closest_slightly_off_red(self):
        """A color close to red should still match index 0."""
        matcher = _make_matcher()
        query = np.array([10, 10, 240], dtype=np.float64)  # near red
        idx = matcher.find_best_match(query)
        assert idx == 0

    def test_closest_slightly_off_green(self):
        matcher = _make_matcher()
        query = np.array([10, 240, 10], dtype=np.float64)
        idx = matcher.find_best_match(query)
        assert idx == 1


class TestFindTopKMatches:
    def test_returns_k_results(self):
        matcher = _make_matcher()
        query = np.array([0, 0, 255], dtype=np.float64)
        results = matcher.find_top_k_matches(query, k=2)
        assert len(results) == 2

    def test_best_match_first(self):
        matcher = _make_matcher()
        query = np.array([0, 0, 255], dtype=np.float64)
        results = matcher.find_top_k_matches(query, k=3)
        assert results[0] == 0  # exact red should be first

    def test_k_exceeds_count(self):
        """When k is larger than the number of colors, return all available."""
        matcher = _make_matcher()
        query = np.array([128, 128, 128], dtype=np.float64)
        results = matcher.find_top_k_matches(query, k=10)
        assert len(results) == 3  # only 3 colors available

    def test_returns_list(self):
        matcher = _make_matcher()
        results = matcher.find_top_k_matches(np.array([0, 0, 0], dtype=np.float64), k=2)
        assert isinstance(results, list)


# ---------------------------------------------------------------------------
# Invalid algorithm
# ---------------------------------------------------------------------------


class TestInvalidAlgorithm:
    def test_invalid_algorithm_raises(self):
        colors = np.array([[255, 0, 0], [0, 255, 0]], dtype=np.float64)
        with pytest.raises(ValueError, match="Unknown algorithm"):
            TileMatcher(colors, algorithm="cosine")

    def test_typo_raises(self):
        colors = np.array([[255, 0, 0]], dtype=np.float64)
        with pytest.raises(ValueError, match="Unknown algorithm"):
            TileMatcher(colors, algorithm="euclidian")


# ---------------------------------------------------------------------------
# Manhattan algorithm
# ---------------------------------------------------------------------------


class TestManhattanAlgorithm:
    def test_exact_match(self):
        matcher = _make_matcher(algorithm="manhattan")
        idx = matcher.find_best_match(np.array([0, 0, 255], dtype=np.float64))
        assert idx == 0

    def test_closest_match(self):
        matcher = _make_matcher(algorithm="manhattan")
        query = np.array([10, 10, 240], dtype=np.float64)
        idx = matcher.find_best_match(query)
        assert idx == 0

    def test_top_k(self):
        matcher = _make_matcher(algorithm="manhattan")
        results = matcher.find_top_k_matches(np.array([0, 0, 255], dtype=np.float64), k=2)
        assert len(results) == 2
        assert results[0] == 0

    def test_get_distance(self):
        matcher = _make_matcher(algorithm="manhattan")
        # Distance from red to itself should be 0
        d = matcher.get_distance(np.array([0, 0, 255], dtype=np.float64), 0)
        assert d == pytest.approx(0.0)

    def test_get_distance_nonzero(self):
        matcher = _make_matcher(algorithm="manhattan")
        d = matcher.get_distance(np.array([0, 0, 255], dtype=np.float64), 1)
        assert d > 0


# ---------------------------------------------------------------------------
# get_distance
# ---------------------------------------------------------------------------


class TestGetDistance:
    def test_zero_distance(self):
        matcher = _make_matcher(algorithm="euclidean")
        d = matcher.get_distance(np.array([0, 0, 255], dtype=np.float64), 0)
        assert d == pytest.approx(0.0)

    def test_symmetric(self):
        matcher = _make_matcher(algorithm="euclidean")
        d_red_to_green = matcher.get_distance(np.array([0, 0, 255], dtype=np.float64), 1)
        # Reverse: query green, component red
        d_green_to_red = matcher.get_distance(np.array([0, 255, 0], dtype=np.float64), 0)
        assert d_red_to_green == pytest.approx(d_green_to_red)
