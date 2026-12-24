#!/usr/bin/env python3
"""Rebuild the bundled tile pool from CC0 artworks of the Art Institute of Chicago.

The museum asks for one download at a time with a one second pause, so a full
run takes a while. Only works flagged as public domain (CC0) are used, and each
tile is recorded in ``CREDITS.csv``.

Usage:
    python scripts/build_pool.py OUTPUT_DIR [--count 800]
"""

import argparse
import csv
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

import cv2
import numpy as np

API = "https://api.artic.edu/api/v1/artworks/search"
IIIF = "https://www.artic.edu/iiif/2"
HEADERS = {
    "User-Agent": "photomosaic-tile-builder/1.0",
    "AIC-User-Agent": "photomosaic-tile-builder/1.0",
    "Content-Type": "application/json",
}
TILE_SIZE = 128
PAUSE = 1.0
TYPES = ["Painting", "Textile", "Print", "Drawing and Watercolor"]
SKIP_WORDS = ("nude", "naked", "bather", "crucif", "martyr", "behead", "corpse", "dead", "erotic")

# Hue, saturation and lightness bins keep the pool colorful instead of mostly brown.
HUES = [(h, h + 29) for h in range(0, 360, 30)]
LIGHTNESS = [(8, 27), (28, 45), (46, 65), (66, 90)]
GREYS = [(0, 12), (13, 25), (26, 38), (39, 50), (51, 62), (63, 74), (75, 86), (87, 100)]


def fetch(url, payload=None):
    data = json.dumps(payload).encode() if payload else None
    request = urllib.request.Request(url, data=data, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def search(hue, saturation, lightness, limit):
    def between(field, bounds):
        return {"range": {field: {"gte": bounds[0], "lte": bounds[1]}}}

    must = [
        {"term": {"is_public_domain": True}},
        {"exists": {"field": "image_id"}},
        {"terms": {"artwork_type_title.keyword": TYPES}},
        between("color.s", saturation),
        between("color.l", lightness),
    ]
    if hue:
        must.append(between("color.h", hue))
    payload = {
        "query": {"bool": {"must": must}},
        "fields": ["id", "title", "artist_title", "date_display", "image_id", "is_public_domain"],
        "limit": limit,
    }
    return json.loads(fetch(API, payload))["data"]


def candidates(count):
    """Interleave the color bins so that every bin is represented."""
    bins = [(hue, (35, 100), light) for hue in HUES for light in LIGHTNESS]
    bins += [(None, (0, 14), light) for light in GREYS]
    per_bin = max(4, round(count * 2.2 / len(bins)))
    found = []
    for hue, saturation, light in bins:
        found.append(search(hue, saturation, light, min(per_bin, 100)))
        time.sleep(PAUSE)
    seen = set()
    for row in range(per_bin):
        for group in found:
            if row >= len(group):
                continue
            art = group[row]
            title = (art["title"] or "").lower()
            if art["image_id"] in seen or not art["is_public_domain"]:
                continue
            if any(word in title for word in SKIP_WORDS):
                continue
            seen.add(art["image_id"])
            yield art


def make_tile(raw):
    image = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        return None
    height, width = image.shape[:2]
    side = int(min(height, width) * 0.8)  # drop frames and paper margins
    top, left = (height - side) // 2, (width - side) // 2
    crop = image[top : top + side, left : left + side]
    return cv2.resize(crop, (TILE_SIZE, TILE_SIZE), interpolation=cv2.INTER_AREA)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output", type=Path)
    parser.add_argument("--count", type=int, default=800)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    rows = []
    for art in candidates(args.count):
        if len(rows) >= args.count:
            break
        name = f"aic-{art['id']}.jpg"
        target = args.output / name
        if not target.exists():
            try:
                tile = make_tile(fetch(f"{IIIF}/{art['image_id']}/full/200,/0/default.jpg"))
            except (urllib.error.URLError, TimeoutError) as error:
                print(f"skip {art['id']}: {error}", flush=True)
                tile = None
            time.sleep(PAUSE)
            if tile is None:
                continue
            cv2.imwrite(str(target), tile, [cv2.IMWRITE_JPEG_QUALITY, 85])
        rows.append(
            [
                name,
                art["title"],
                art["artist_title"] or "Unknown",
                art["date_display"] or "",
                f"https://www.artic.edu/artworks/{art['id']}",
            ]
        )
        if len(rows) % 50 == 0:
            print(f"{len(rows)} tiles", flush=True)

    with open(args.output / "CREDITS.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["file", "title", "artist", "date", "source"])
        writer.writerows(sorted(rows))
    print(f"done: {len(rows)} tiles", flush=True)


if __name__ == "__main__":
    main()
