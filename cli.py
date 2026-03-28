#!/usr/bin/env python3
"""
mosavid CLI
Main CLI for generating photomosaic videos and images.

Usage:
    mosavid satisfying --input photo.jpg --output video.mp4
    mosavid timelapse --input photo.jpg --duration 30
    mosavid comparison --input photo.jpg --style wipe
    mosavid preset --input photo.jpg --preset short
"""

import logging
import os
from typing import Optional

import click
import cv2
import numpy as np

# Import modules
from audio.audio_manager import AudioManager
from config.presets import PRESETS, get_preset
from config.settings import ANIMATION_TYPES, PLACEMENT_ORDERS, RESOLUTIONS, get_resolution
from core.aspect_ratio_handler import AspectRatioConfig, AspectRatioHandler
from core.component_loader import ComponentLoader
from core.mosaic_engine import MosaicEngine
from core.tile_matcher import TileMatcher
from effects.animations import AnimationType
from effects.text_overlay import TextOverlay
from generators.base_generator import VideoConfig
from generators.comparison_generator import ComparisonVideoGenerator, SideBySideGenerator
from generators.satisfying_generator import FastSatisfyingGenerator, SatisfyingVideoGenerator
from generators.timelapse_generator import AdaptiveTimelapseGenerator, TimelapseVideoGenerator


def create_mosaic_engine(
    input_path: str, pool_path: str, stride: int, aspect_ratio: Optional[str] = None
) -> MosaicEngine:
    """Create the mosaic engine."""
    # Load image
    input_image = cv2.imread(input_path)
    if input_image is None:
        if not os.path.exists(input_path):
            raise click.ClickException(f"Input image not found: {input_path}")
        raise click.ClickException(
            f"Failed to load image: {input_path}\n"
            "The file exists but could not be read. Check that it is a valid image format."
        )

    # Aspect ratio processing
    if aspect_ratio:
        ar_map = {"16:9": (16, 9), "9:16": (9, 16), "1:1": (1, 1)}
        click.echo(f"Applying {aspect_ratio} aspect ratio...")
        original_size = f"{input_image.shape[1]}x{input_image.shape[0]}"
        ar_handler = AspectRatioHandler(
            AspectRatioConfig(target_ratio=ar_map[aspect_ratio], fill_mode="edge_extend")
        )
        input_image = ar_handler.apply_aspect_ratio(input_image, stride)
        click.echo(f"  -> {original_size} -> {input_image.shape[1]}x{input_image.shape[0]}")

    # Load components
    click.echo(f"Loading component images: {pool_path}")
    loader = ComponentLoader(pool_path, stride)
    loader.load_components()
    click.echo(f"  -> {loader.component_count} images loaded")

    # Create matcher
    matcher = TileMatcher(loader.avg_colors)

    # Create engine
    engine = MosaicEngine(input_image, loader, matcher, stride)
    click.echo(f"  -> {engine.total_tiles} tile ({engine.tiles_x}x{engine.tiles_y})")

    return engine


def get_auto_resolution(engine: MosaicEngine) -> tuple:
    """Calculate automatic resolution based on mosaic dimensions."""
    output_w, output_h = engine.output_dimensions
    return (output_w, output_h)


def setup_audio(
    music_path: Optional[str], sound_effects: bool, sounds_dir: str = "assets/sounds"
) -> Optional[AudioManager]:
    """Set up the audio manager."""
    if not music_path and not sound_effects:
        return None

    manager = AudioManager(music_path)

    if music_path and os.path.exists(music_path):
        manager.set_background_music(music_path, volume=0.5)
        click.echo(f"Music added: {music_path}")

    return manager


# CLI Group
@click.group()
@click.version_option(version="0.1.0", prog_name="mosavid")
@click.option("--verbose", "-v", is_flag=True, help="Verbose output")
@click.option("--quiet", "-q", is_flag=True, help="Minimal output")
def cli(verbose, quiet):
    """
    mosavid - Photomosaic Video Generator

    Generate artistic mosaic videos from images.

    Examples:

      mosavid satisfying -i photo.jpg -o output.mp4

      mosavid timelapse -i photo.jpg --duration 30

      mosavid preset -i photo.jpg --preset short

      mosavid list-options
    """
    if quiet:
        logging.basicConfig(level=logging.ERROR, format="%(message)s")
    elif verbose:
        logging.basicConfig(level=logging.DEBUG, format="%(levelname)s - %(message)s")
    else:
        logging.basicConfig(level=logging.INFO, format="%(message)s")


@cli.command()
@click.option("--input", "-i", "input_path", required=True, help="Input image path")
@click.option("--output", "-o", default="data/satisfying.mp4", help="Output video path")
@click.option("--pool", "-p", default="face", help="Component images directory")
@click.option(
    "--stride", "-s", default=10, type=click.IntRange(min=1, max=500), help="Tile size (pixels)"
)
@click.option(
    "--tiles-per-second",
    "-t",
    default=5.0,
    type=click.FloatRange(min=0.1, max=1000.0),
    help="Tiles per second",
)
@click.option(
    "--animation",
    "-a",
    default="drop_in",
    type=click.Choice(ANIMATION_TYPES),
    help="Animation type",
)
@click.option(
    "--order", default="row_by_row", type=click.Choice(PLACEMENT_ORDERS), help="Placement order"
)
@click.option("--music", "-m", default=None, help="Background music file")
@click.option("--sound-effects/--no-sound-effects", default=False, help="Sound effects")
@click.option("--title", default=None, help="Video title")
@click.option("--progress/--no-progress", default=False, help="Progress indicator")
@click.option("--easing/--no-easing", default=True, help="Ease-in-out speed curve for tile placement")
@click.option(
    "--resolution",
    "-r",
    default="auto",
    type=click.Choice(list(RESOLUTIONS.keys())),
    help="Video resolution (auto=image dimensions)",
)
@click.option("--fps", default=30, type=click.IntRange(min=1, max=120), help="Frame per second")
@click.option(
    "--aspect-ratio",
    "-ar",
    "aspect_ratio",
    default=None,
    type=click.Choice(["16:9", "9:16", "1:1"]),
    help="Video aspect ratio (gaps are filled with mosaic if image doesn't fit)",
)
def satisfying(
    input_path: str,
    output: str,
    pool: str,
    stride: int,
    tiles_per_second: float,
    animation: str,
    order: str,
    music: Optional[str],
    sound_effects: bool,
    title: Optional[str],
    progress: bool,
    easing: bool,
    resolution: str,
    fps: int,
    aspect_ratio: Optional[str],
):
    """
    Generate a satisfying/ASMR-style mosaic video.

    Tiles are placed one by one with animation.
    """
    click.echo("=" * 50)
    click.echo("SATISFYING VIDEO GENERATOR")
    click.echo("=" * 50)

    # Create engine
    engine = create_mosaic_engine(input_path, pool, stride, aspect_ratio)

    # Video config - use mosaic dimensions if auto
    if resolution == "auto":
        width, height = get_auto_resolution(engine)
        click.echo(f"  -> Automatic resolution: {width}x{height}")
    else:
        width, height = get_resolution(resolution)

    config = VideoConfig(
        width=width, height=height, fps=fps, output_path=output, progress_enabled=progress
    )

    # Animation type
    anim_type = AnimationType(animation)

    # Create generator
    generator = SatisfyingVideoGenerator(
        mosaic_engine=engine,
        config=config,
        tiles_per_second=tiles_per_second,
        animation_type=anim_type,
        placement_order=order,
        speed_easing=easing,
    )

    # Add title
    if title:
        text_overlay = TextOverlay()
        text_overlay.add_title(title, "top_center", duration=5.0)
        generator.set_text_overlay(text_overlay)

    # Add audio
    audio = setup_audio(music, sound_effects)
    if audio:
        generator.set_audio_manager(audio)

    # Generate video
    click.echo("\nGenerating video...")
    output_path = generator.generate()

    click.echo("\n" + "=" * 50)
    click.echo(f"Video saved: {output_path}")
    click.echo("=" * 50)


@cli.command()
@click.option("--input", "-i", "input_path", required=True, help="Input image path")
@click.option("--output", "-o", default="data/timelapse.mp4", help="Output video path")
@click.option("--pool", "-p", default="face", help="Component images directory")
@click.option(
    "--stride", "-s", default=10, type=click.IntRange(min=1, max=500), help="Tile size (pixels)"
)
@click.option(
    "--duration",
    "-d",
    default=30.0,
    type=click.FloatRange(min=1.0),
    help="Target video duration (seconds)",
)
@click.option(
    "--order", default="row_by_row", type=click.Choice(PLACEMENT_ORDERS), help="Placement order"
)
@click.option(
    "--adaptive/--no-adaptive", default=False, help="Adaptive speed (start slow, speed up)"
)
@click.option("--music", "-m", default=None, help="Background music file")
@click.option("--title", default=None, help="Video title")
@click.option("--progress/--no-progress", default=False, help="Progress indicator")
@click.option("--easing/--no-easing", default=True, help="Ease-in-out speed curve for tile placement")
@click.option(
    "--resolution",
    "-r",
    default="1080p",
    type=click.Choice(list(RESOLUTIONS.keys())),
    help="Video resolution",
)
def timelapse(
    input_path: str,
    output: str,
    pool: str,
    stride: int,
    duration: float,
    order: str,
    adaptive: bool,
    music: Optional[str],
    title: Optional[str],
    progress: bool,
    easing: bool,
    resolution: str,
):
    """
    Generate a timelapse/accelerated mosaic video.

    Accelerated video that completes within the specified duration.
    """
    click.echo("=" * 50)
    click.echo("TIMELAPSE VIDEO GENERATOR")
    click.echo("=" * 50)

    engine = create_mosaic_engine(input_path, pool, stride)

    width, height = get_resolution(resolution)
    config = VideoConfig(
        width=width, height=height, fps=30, output_path=output, progress_enabled=progress
    )

    # Select generator
    if adaptive:
        generator = AdaptiveTimelapseGenerator(
            mosaic_engine=engine,
            config=config,
            duration_seconds=duration,
            placement_order=order,
            speed_easing=easing,
        )
    else:
        generator = TimelapseVideoGenerator(
            mosaic_engine=engine, config=config, duration_seconds=duration, placement_order=order
        )

    if title:
        text_overlay = TextOverlay()
        text_overlay.add_title(title, "top_center", duration=3.0)
        generator.set_text_overlay(text_overlay)

    audio = setup_audio(music, False)
    if audio:
        generator.set_audio_manager(audio)

    click.echo("\nGenerating video...")
    output_path = generator.generate()

    click.echo("\n" + "=" * 50)
    click.echo(f"Video saved: {output_path}")
    click.echo("=" * 50)


@cli.command()
@click.option("--input", "-i", "input_path", required=True, help="Input image path")
@click.option("--output", "-o", default="data/comparison.mp4", help="Output video path")
@click.option("--pool", "-p", default="face", help="Component images directory")
@click.option(
    "--stride", "-s", default=10, type=click.IntRange(min=1, max=500), help="Tile size (pixels)"
)
@click.option(
    "--style",
    default="wipe",
    type=click.Choice(["wipe", "fade", "slide", "slider", "side_by_side"]),
    help="Comparison style",
)
@click.option(
    "--hold-time", default=3.0, type=click.FloatRange(min=0.1), help="Hold duration (seconds)"
)
@click.option(
    "--transition-time",
    default=2.0,
    type=click.FloatRange(min=0.1),
    help="Transition duration (seconds)",
)
@click.option("--music", "-m", default=None, help="Background music file")
@click.option("--title", default=None, help="Video title")
@click.option(
    "--resolution",
    "-r",
    default="1080p",
    type=click.Choice(list(RESOLUTIONS.keys())),
    help="Video resolution",
)
def comparison(
    input_path: str,
    output: str,
    pool: str,
    stride: int,
    style: str,
    hold_time: float,
    transition_time: float,
    music: Optional[str],
    title: Optional[str],
    resolution: str,
):
    """
    Generate a before-after comparison video.

    Shows the original and mosaic images with transitions or side by side.
    """
    click.echo("=" * 50)
    click.echo("COMPARISON VIDEO GENERATOR")
    click.echo("=" * 50)

    engine = create_mosaic_engine(input_path, pool, stride)

    width, height = get_resolution(resolution)
    config = VideoConfig(width=width, height=height, fps=30, output_path=output)

    # Select generator
    if style == "side_by_side":
        generator = SideBySideGenerator(mosaic_engine=engine, config=config, duration=hold_time * 2)
    else:
        generator = ComparisonVideoGenerator(
            mosaic_engine=engine,
            config=config,
            comparison_style=style,
            hold_duration=hold_time,
            transition_duration=transition_time,
        )

    if title:
        text_overlay = TextOverlay()
        text_overlay.add_title(title, "top_center", duration=hold_time)
        generator.set_text_overlay(text_overlay)

    audio = setup_audio(music, False)
    if audio:
        generator.set_audio_manager(audio)

    click.echo("\nGenerating video...")
    output_path = generator.generate()

    click.echo("\n" + "=" * 50)
    click.echo(f"Video saved: {output_path}")
    click.echo("=" * 50)


@cli.command()
@click.option("--input", "-i", "input_path", required=True, help="Input image path")
@click.option("--output", "-o", default=None, help="Output video path (auto-generated)")
@click.option("--pool", "-p", default="face", help="Component images directory")
@click.option(
    "--preset",
    "-P",
    "preset_name",
    required=True,
    type=click.Choice(list(PRESETS.keys())),
    help="Video preset",
)
@click.option("--music", "-m", default=None, help="Background music file")
@click.option("--title", default=None, help="Video title")
def preset(
    input_path: str,
    output: Optional[str],
    pool: str,
    preset_name: str,
    music: Optional[str],
    title: Optional[str],
):
    """
    Generate a video using a preset.

    Presets contain optimized settings.
    """
    click.echo("=" * 50)
    click.echo("PRESET VIDEO GENERATOR")
    click.echo("=" * 50)

    p = get_preset(preset_name)
    if p is None:
        raise click.ClickException(f"Preset not found: {preset_name}")

    click.echo(f"Preset: {p.name}")
    click.echo(f"  -> {p.description}")

    # Output path
    if output is None:
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        output = f"data/{base_name}_{preset_name}.mp4"

    engine = create_mosaic_engine(input_path, pool, p.stride)

    config = VideoConfig(
        width=p.resolution[0],
        height=p.resolution[1],
        fps=p.fps,
        output_path=output,
        progress_enabled=p.include_progress,
    )

    # Animation type
    anim_type = AnimationType(p.animation) if p.animation in ANIMATION_TYPES else AnimationType.NONE

    # Create generator (satisfying-based)
    generator = SatisfyingVideoGenerator(
        mosaic_engine=engine,
        config=config,
        tiles_per_second=p.tiles_per_second,
        animation_type=anim_type,
        placement_order=p.placement_order,
    )

    if title:
        text_overlay = TextOverlay()
        text_overlay.add_title(title, "top_center", duration=3.0)
        generator.set_text_overlay(text_overlay)

    audio = setup_audio(music, p.include_sound_effects)
    if audio:
        audio.volume = p.background_music_volume
        generator.set_audio_manager(audio)

    click.echo("\nGenerating video...")
    output_path = generator.generate()

    click.echo("\n" + "=" * 50)
    click.echo(f"Video saved: {output_path}")
    click.echo("=" * 50)


@cli.command()
def list_options():
    """List available options."""
    click.echo("=" * 50)
    click.echo("AVAILABLE OPTIONS")
    click.echo("=" * 50)

    click.echo("\n[PRESETS]")
    for name, p in PRESETS.items():
        click.echo(f"  {name}: {p.description}")

    click.echo("\n[RESOLUTIONS]")
    for name, (w, h) in RESOLUTIONS.items():
        click.echo(f"  {name}: {w}x{h}")

    click.echo("\n[ANIMATIONS]")
    for anim in ANIMATION_TYPES:
        click.echo(f"  {anim}")

    click.echo("\n[PLACEMENT ORDERS]")
    for order in PLACEMENT_ORDERS:
        click.echo(f"  {order}")


@cli.command()
@click.option("--input", "-i", "input_path", required=True, help="Input image path")
@click.option("--output", "-o", default="data/quick_test.mp4", help="Output video path")
@click.option("--pool", "-p", default="face", help="Component images directory")
def quick_test(input_path: str, output: str, pool: str):
    """
    Generate a quick test video (5-10 seconds).

    Use this to verify that the settings are working correctly.
    """
    click.echo("Generating quick test video...")

    engine = create_mosaic_engine(input_path, pool, stride=30)

    config = VideoConfig(width=640, height=360, fps=15, output_path=output, progress_enabled=False)

    generator = FastSatisfyingGenerator(
        mosaic_engine=engine, config=config, tiles_per_frame=5, placement_order="row_by_row"
    )

    output_path = generator.generate()
    click.echo(f"Test video: {output_path}")


@cli.command()
@click.option("--input", "-i", "input_path", required=True, help="Input image path")
@click.option("--output", "-o", default="data/mosaic.png", help="Output image path")
@click.option("--pool", "-p", default="face", help="Component images directory")
@click.option(
    "--stride", "-s", default=10, type=click.IntRange(min=1, max=500), help="Tile size (pixels)"
)
@click.option(
    "--aspect-ratio",
    "-ar",
    "aspect_ratio",
    default=None,
    type=click.Choice(["16:9", "9:16", "1:1"]),
    help="Image aspect ratio",
)
def image(input_path: str, output: str, pool: str, stride: int, aspect_ratio: Optional[str]):
    """Generate a static mosaic image (no video)."""
    click.echo("=" * 50)
    click.echo("MOSAIC IMAGE GENERATOR")
    click.echo("=" * 50)

    engine = create_mosaic_engine(input_path, pool, stride, aspect_ratio)

    click.echo("\nGenerating mosaic...")
    mosaic = engine.generate_mosaic()

    output_dir = os.path.dirname(output)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)

    cv2.imwrite(output, mosaic)
    click.echo(f"\nImage saved: {output}")
    click.echo(f"  -> {mosaic.shape[1]}x{mosaic.shape[0]} pixels")


@cli.command()
@click.option("--input", "-i", "input_path", required=True, help="Input video path")
@click.option("--output", "-o", default="data/video_mosaic.mp4", help="Output video path")
@click.option("--pool", "-p", default="face", help="Component images directory")
@click.option(
    "--stride", "-s", default=10, type=click.IntRange(min=1, max=500), help="Tile size (pixels)"
)
@click.option(
    "--overlay-ratio",
    default=0.0,
    type=click.FloatRange(min=0.0, max=0.5),
    help="Show original in corner (0=off, 0.2=20%% of frame)",
)
def video(input_path, output, pool, stride, overlay_ratio):
    """Generate a mosaic video from a video file (frame-by-frame)."""
    click.echo("=" * 50)
    click.echo("VIDEO-TO-VIDEO MOSAIC GENERATOR")
    click.echo("=" * 50)

    # Open video
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise click.ClickException(f"Failed to open video: {input_path}")

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS)) or 30
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    click.echo(f"Input: {width}x{height} @ {fps}fps, {total_frames} frames")

    # Load components once
    click.echo(f"Loading component images: {pool}")
    loader = ComponentLoader(pool, stride)
    loader.load_components()
    click.echo(f"  -> {loader.component_count} images loaded")

    matcher = TileMatcher(loader.avg_colors)

    # Calculate output dimensions (align to stride)
    out_w = (width // stride) * stride
    out_h = (height // stride) * stride
    tiles_x = out_w // stride
    tiles_y = out_h // stride
    click.echo(f"  -> Output: {out_w}x{out_h} ({tiles_x}x{tiles_y} tiles)")

    # Create output directory
    output_dir = os.path.dirname(output)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)

    # Create video writer
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(output, fourcc, fps, (out_w, out_h))
    if not out.isOpened():
        cap.release()
        raise click.ClickException(f"Failed to create video writer: {output}")

    click.echo("\nProcessing frames...")

    try:
        from tqdm import tqdm

        frame_iter = tqdm(range(total_frames), desc="Processing")
    except ImportError:
        frame_iter = range(total_frames)

    for _ in frame_iter:
        ret, frame = cap.read()
        if not ret:
            break

        # Crop to stride-aligned dimensions
        cropped = frame[:out_h, :out_w]

        # Build mosaic for this frame
        mosaic_frame = np.zeros((out_h, out_w, 3), dtype=np.uint8)
        for gy in range(tiles_y):
            for gx in range(tiles_x):
                x, y = gx * stride, gy * stride
                tile = cropped[y : y + stride, x : x + stride]
                avg_color = np.mean(tile, axis=(0, 1))
                idx = matcher.find_best_match(avg_color)
                component = loader.get_component_by_index(idx)
                mosaic_frame[y : y + stride, x : x + stride] = component

        # Optional: overlay original in corner
        if overlay_ratio > 0:
            ow = int(out_w * overlay_ratio)
            oh = int(out_h * overlay_ratio)
            overlay = cv2.resize(cropped, (ow, oh))
            mosaic_frame[out_h - oh :, out_w - ow :] = overlay

        out.write(mosaic_frame)

    cap.release()
    out.release()

    click.echo(f"\nVideo saved: {output}")


if __name__ == "__main__":
    cli()
