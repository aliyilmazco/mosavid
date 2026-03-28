"""
Shared fixtures for mosavid test suite.
"""

import os
import sys

import cv2
import numpy as np
import pytest

# Ensure the project root is on sys.path so that imports work.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core.component_loader import ComponentLoader  # noqa: E402
from core.mosaic_engine import MosaicEngine  # noqa: E402
from core.tile_matcher import TileMatcher  # noqa: E402


@pytest.fixture
def sample_image():
    """
    Create a 100x100 BGR image with four known color quadrants:
      top-left     = red     (BGR: 0, 0, 255)
      top-right    = green   (BGR: 0, 255, 0)
      bottom-left  = blue    (BGR: 255, 0, 0)
      bottom-right = yellow  (BGR: 0, 255, 255)
    """
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    # Top-left: red
    img[0:50, 0:50] = [0, 0, 255]
    # Top-right: green
    img[0:50, 50:100] = [0, 255, 0]
    # Bottom-left: blue
    img[50:100, 0:50] = [255, 0, 0]
    # Bottom-right: yellow
    img[50:100, 50:100] = [0, 255, 255]
    return img


@pytest.fixture
def sample_components_dir(tmp_path):
    """
    Create 10 small (10x10) solid-color PNG files in a temporary directory.
    Colors span from pure blue through green to red in BGR space.
    """
    colors = [
        (0, 0, 255),  # red
        (0, 128, 255),  # orange-ish
        (0, 255, 255),  # yellow
        (0, 255, 128),  # chartreuse
        (0, 255, 0),  # green
        (128, 255, 0),  # spring green
        (255, 255, 0),  # cyan
        (255, 128, 0),  # azure
        (255, 0, 0),  # blue
        (255, 0, 128),  # violet
    ]
    comp_dir = tmp_path / "components"
    comp_dir.mkdir()

    for i, color in enumerate(colors):
        tile = np.full((10, 10, 3), color, dtype=np.uint8)
        path = str(comp_dir / f"tile_{i:02d}.png")
        cv2.imwrite(path, tile)

    return str(comp_dir)


@pytest.fixture
def sample_engine(sample_image, sample_components_dir):
    """
    Build a MosaicEngine from the sample image and sample components.
    Uses stride=10 so 100x100 image yields 10x10 = 100 tiles.
    """
    loader = ComponentLoader(sample_components_dir, tile_size=10)
    loader.load_components()
    matcher = TileMatcher(loader.avg_colors)
    engine = MosaicEngine(
        input_image=sample_image,
        component_loader=loader,
        tile_matcher=matcher,
        stride=10,
    )
    return engine
