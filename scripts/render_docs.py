#!/usr/bin/env python3
"""
Render the images and GIFs of the README into docs/gifs.

    python scripts/render_docs.py            # everything
    python scripts/render_docs.py orders     # only one of them
"""

from __future__ import annotations

import logging
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image, ImageDraw

from mosavid.config.settings import BUNDLED_POOL, PLACEMENT_ORDERS
from mosavid.core.component_loader import ComponentLoader
from mosavid.core.fitting import fit_frame
from mosavid.core.images import read_image, write_image
from mosavid.core.mosaic_engine import MosaicEngine
from mosavid.core.tile_matcher import TileMatcher
from mosavid.effects.animations import AnimationType
from mosavid.effects.text_overlay import load_font
from mosavid.generators.base_generator import VideoConfig
from mosavid.generators.satisfying_generator import SatisfyingVideoGenerator
from mosavid.media import VideoWriter, read_frames

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "docs" / "gifs"
LANDSCAPE = ROOT / "examples" / "great-wave.jpg"
PORTRAIT = ROOT / "examples" / "mona-lisa.jpg"

PAPER = (255, 255, 255)
INK = (40, 40, 40)
GAP = 12
LABEL = 30


def ffmpeg(*arguments) -> None:
    command = [get_ffmpeg_exe(), "-y", "-loglevel", "error", *map(str, arguments)]
    subprocess.run(command, check=True)


def mosavid(*arguments) -> None:
    command = [sys.executable, "-m", "mosavid", "--quiet", *map(str, arguments)]
    subprocess.run(command, check=True)


def to_gif(
    video: Path, name: str, width: int, fps: int, speed: float = 1, build: bool = True
) -> None:
    """
    Encode a video as a small GIF with its own palette.

    A build starts with one second of the finished mosaic, because its first frames are empty.
    """
    chain = (
        f"setpts=PTS/{speed},fps={fps},scale={width}:-1:flags=area,split[a][b];"
        "[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=none:diff_mode=rectangle"
    )
    source = ["-i", video]
    if build:
        source = ["-sseof", -0.1, "-i", video, "-i", video]
        hold = f"tpad=stop_mode=clone:stop_duration={speed}"
        chain = f"[0:v]{hold}[end];[end][1:v]concat=n=2,{chain}"
    ffmpeg(*source, "-filter_complex", chain, "-loop", "0", TARGET / name)


def grid(pictures: list[np.ndarray], labels: list[str], columns: int) -> np.ndarray:
    """Put pictures of the same size side by side, each with its name below."""
    height, width = pictures[0].shape[:2]
    rows = -(-len(pictures) // columns)
    page = Image.new(
        "RGB",
        (columns * (width + GAP) - GAP, rows * (height + LABEL + GAP) - GAP),
        PAPER,
    )
    draw = ImageDraw.Draw(page)
    font = load_font(None, 17)
    for index, (picture, label) in enumerate(zip(pictures, labels, strict=True)):
        x = index % columns * (width + GAP)
        y = index // columns * (height + LABEL + GAP)
        page.paste(Image.fromarray(picture[:, :, ::-1]), (x, y))
        draw.text((x + width / 2, y + height + LABEL / 2), label, INK, font, anchor="mm")
    return np.array(page)[:, :, ::-1]


def animated_grid(videos: list[Path], labels: list[str], size, columns, fps, name, folder) -> None:
    streams = [read_frames(str(video), *size, fps) for video in videos]
    pages = [grid(list(pictures), labels, columns) for pictures in zip(*streams, strict=False)]
    height, width = pages[0].shape[:2]
    with VideoWriter(str(folder / "grid.mp4"), width, height, fps) as writer:
        for page in pages:
            writer.write(page)
    to_gif(folder / "grid.mp4", name, width, fps)


def engine_for(image: np.ndarray, stride: int) -> MosaicEngine:
    loader = ComponentLoader(BUNDLED_POOL, stride)
    loader.load_components()
    return MosaicEngine(image, loader, TileMatcher(loader.avg_colors), stride)


def build_video(engine: MosaicEngine, path: Path, seconds: float, fps: int, **options) -> Path:
    width, height = engine.output_dimensions
    SatisfyingVideoGenerator(
        engine,
        VideoConfig(width, height, fps, str(path)),
        tiles_per_second=engine.total_tiles / seconds,
        **options,
    ).generate()
    return path


def animations(folder: Path) -> None:
    """Large tiles and long animations, so that the movement can be seen."""
    image = cv2.resize(read_image(str(LANDSCAPE)), (240, 160), interpolation=cv2.INTER_AREA)
    engine = engine_for(image, 20)
    kinds = [kind for kind in AnimationType if kind != AnimationType.NONE]
    videos = [
        build_video(
            engine, folder / f"{kind.value}.mp4", 5, 15, animation_type=kind, animation_frames=9
        )
        for kind in kinds
    ]
    names = [kind.value for kind in kinds]
    animated_grid(videos, names, (240, 160), 3, 15, "animations.gif", folder)


def orders(folder: Path) -> None:
    image = cv2.resize(read_image(str(LANDSCAPE)), (240, 160), interpolation=cv2.INTER_AREA)
    engine = engine_for(image, 8)
    videos = [
        build_video(
            engine,
            folder / f"{order}.mp4",
            4,
            12,
            animation_type=AnimationType.NONE,
            placement_order=order,
            speed_easing=False,
        )
        for order in PLACEMENT_ORDERS
    ]
    animated_grid(videos, list(PLACEMENT_ORDERS), (240, 160), 3, 12, "orders.gif", folder)


def strides(_: Path) -> None:
    image = read_image(str(PORTRAIT))
    pictures = []
    for stride in (8, 16, 32):
        mosaic = engine_for(image, stride).generate_mosaic()
        face = mosaic[80:720, 144:784]
        pictures.append(cv2.resize(face, (320, 320), interpolation=cv2.INTER_AREA))
    labels = ["--stride 8", "--stride 16", "--stride 32"]
    write_image(str(TARGET / "strides.png"), grid(pictures, labels, 3))


def fit(folder: Path) -> None:
    pictures = []
    for mode in ("pad", "crop", "extend"):
        video = folder / f"{mode}.mp4"
        mosavid("timelapse", "-i", LANDSCAPE, "-o", video, "-d", 1, "-r", "shorts", "--fit", mode)
        *_, last = read_frames(str(video), 1080, 1920, 30)
        pictures.append(cv2.resize(last, (234, 416), interpolation=cv2.INTER_AREA))
    write_image(str(TARGET / "fit.png"), grid(pictures, ["pad", "crop", "extend"], 3))


def image(folder: Path) -> None:
    mosavid("image", "-i", LANDSCAPE, "-o", folder / "image.png", "-s", 10)
    mosaic = read_image(str(folder / "image.png"))
    height = round(960 * mosaic.shape[0] / mosaic.shape[1])
    write_image(str(TARGET / "image.png"), fit_frame(mosaic, 960, height))


def satisfying(folder: Path) -> None:
    video = folder / "out.mp4"
    mosavid("satisfying", "-i", LANDSCAPE, "-o", video, "-s", 20, "-t", 200, "--order", "spiral")
    to_gif(video, "satisfying.gif", 640, 12, speed=1.6)


def timelapse(folder: Path) -> None:
    video = folder / "out.mp4"
    mosavid(
        *("timelapse", "-i", LANDSCAPE, "-o", video, "-s", 10, "-d", 8),
        *("--adaptive", "--order", "diagonal", "-r", "auto"),
    )
    to_gif(video, "timelapse.gif", 480, 10)


def comparison(folder: Path) -> None:
    video = folder / "out.mp4"
    mosavid(
        *("comparison", "-i", LANDSCAPE, "-o", video, "-s", 10, "--style", "slider"),
        *("-r", "auto", "--hold-time", 2, "--transition-time", 1.5),
    )
    to_gif(video, "comparison.gif", 480, 10, build=False)


def preset(folder: Path) -> None:
    video = folder / "out.mp4"
    mosavid("preset", "-i", PORTRAIT, "-o", video, "-P", "instagram_reel")
    to_gif(video, "preset.gif", 270, 10, speed=8)


def video(folder: Path) -> None:
    """The input is a slow camera move over the painting."""
    clip = folder / "clip.mp4"
    move = "zoompan=z='1.3+0.5*on/80':x='(iw-iw/zoom)*on/80':y='(ih-ih/zoom)/2':d=80:s=960x540"
    ffmpeg("-i", LANDSCAPE, "-vf", f"{move}:fps=20", "-pix_fmt", "yuv420p", clip)
    mosavid("video", "-i", clip, "-o", folder / "out.mp4", "-s", 12, "--overlay-ratio", 0.3)
    to_gif(folder / "out.mp4", "video.gif", 400, 6, build=False)


RENDERERS = {
    function.__name__: function
    for function in (
        *(animations, orders, strides, fit, image),
        *(satisfying, timelapse, comparison, preset, video),
    )
}


def render(name: str) -> str:
    with tempfile.TemporaryDirectory() as folder:
        RENDERERS[name](Path(folder))
    return name


def main() -> None:
    names = sys.argv[1:] or list(RENDERERS)
    unknown = [name for name in names if name not in RENDERERS]
    if unknown:
        sys.exit(f"Unknown: {', '.join(unknown)}. Choose from: {', '.join(RENDERERS)}")
    logging.getLogger("mosavid").setLevel(logging.ERROR)  # No progress bars
    TARGET.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for name in pool.map(render, names):
            print(name)


if __name__ == "__main__":
    main()
