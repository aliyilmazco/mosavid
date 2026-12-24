"""Tests for the tile images that ship with the package."""

import csv
from pathlib import Path

from mosavid.config.settings import BUNDLED_POOL
from mosavid.core.component_loader import ComponentLoader


def test_every_tile_is_credited():
    pool = Path(BUNDLED_POOL)
    with open(pool / "CREDITS.csv", newline="", encoding="utf-8") as handle:
        credited = {row["file"]: row["source"] for row in csv.DictReader(handle)}
    assert set(credited) == {path.name for path in pool.glob("*.jpg")}
    assert all(url.startswith("https://www.artic.edu/artworks/") for url in credited.values())


def test_pool_covers_dark_bright_and_colorful_tiles():
    loader = ComponentLoader(BUNDLED_POOL, 16)
    _, colors = loader.load_components()
    assert loader.component_count >= 500
    brightness = colors.mean(axis=1)
    assert brightness.min() < 40
    assert brightness.max() > 215
    for channel in range(3):  # Tiles that lean clearly towards blue, green and red
        others = [other for other in range(3) if other != channel]
        assert (colors[:, channel] - colors[:, others].max(axis=1)).max() > 15
