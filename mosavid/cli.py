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
from fractions import Fraction
from math import sqrt
from typing import Optional

import click
import cv2

from mosavid import __version__
from mosavid.audio.audio_manager import AudioManager
from mosavid.audio.sound_effects import SoundEffectManager
from mosavid.config.presets import PRESETS
from mosavid.config.settings import (
    ANIMATION_TYPES,
    BUNDLED_POOL,
    PLACEMENT_ORDERS,
    RESOLUTIONS,
    get_resolution,
)
from mosavid.core.aspect_ratio_handler import AspectRatioConfig, AspectRatioHandler
from mosavid.core.component_loader import ComponentLoader
from mosavid.core.fitting import crop_to_aspect, fit_frame
from mosavid.core.images import read_image, write_image
from mosavid.core.mosaic_engine import MosaicEngine
from mosavid.core.tile_matcher import TileMatcher
from mosavid.effects.animations import AnimationType
from mosavid.effects.text_overlay import TextOverlay, TextStyle
from mosavid.generators.base_generator import VideoConfig, progress_bar
from mosavid.generators.comparison_generator import ComparisonVideoGenerator, SideBySideGenerator
from mosavid.generators.satisfying_generator import (
    FastSatisfyingGenerator,
    SatisfyingVideoGenerator,
)
from mosavid.generators.timelapse_generator import (
    AdaptiveTimelapseGenerator,
    TimelapseVideoGenerator,
)
from mosavid.media import MediaError, VideoWriter, copy_audio, read_frames

logger = logging.getLogger(__name__)

ASPECT_RATIOS = {"16:9": (16, 9), "9:16": (9, 16), "1:1": (1, 1)}

VIDEO_EXTENSIONS = (".mp4", ".mov", ".m4v", ".mkv")

# Phones and browsers cannot play more than 4K
MAX_AUTO_PIXELS = 3840 * 2160
MAX_AUTO_SIDE = 3840


def echo(message: str = "") -> None:
    """Print a message unless --quiet is set."""
    context = click.get_current_context(silent=True)
    if context is None or not context.find_root().params.get("quiet"):
        click.echo(message)


# ---------------------------------------------------------------------------
# Shared options
# ---------------------------------------------------------------------------

EXISTING_FILE = click.Path(exists=True, dir_okay=False)

input_image_option = click.option(
    "--input",
    "-i",
    "input_path",
    required=True,
    is_eager=True,  # Checked first, the output is compared with it
    type=EXISTING_FILE,
    help="Input image path",
)
pool_option = click.option(
    "--pool",
    "-p",
    default=BUNDLED_POOL,
    show_default="800 bundled artworks",
    type=click.Path(exists=True, file_okay=False),
    help="Directory with your own tile images",
)
stride_option = click.option(
    "--stride", "-s", default=10, type=click.IntRange(min=1, max=500), help="Tile size (pixels)"
)
order_option = click.option(
    "--order", default="row_by_row", type=click.Choice(PLACEMENT_ORDERS), help="Placement order"
)
music_option = click.option(
    "--music", "-m", default=None, type=EXISTING_FILE, help="Background music file"
)
title_option = click.option("--title", default=None, help="Video title")
progress_option = click.option("--progress/--no-progress", default=False, help="Progress indicator")
aspect_ratio_option = click.option(
    "--aspect-ratio",
    "-ar",
    "aspect_ratio",
    default=None,
    type=click.Choice(list(ASPECT_RATIOS)),
    help="Extend the image to this shape; the gaps are filled with mosaic",
)


def check_output(ctx: click.Context, _, output: Optional[str]) -> Optional[str]:
    """Refuse outputs that would fail after a long render or replace the input."""
    if output is None:
        return None
    input_path = ctx.params.get("input_path")
    if input_path and os.path.realpath(output) == os.path.realpath(input_path):
        raise click.BadParameter("Input and output are the same file")
    if ctx.command.name == "image":
        supported = cv2.haveImageWriter(output)
    else:
        supported = output.lower().endswith(VIDEO_EXTENSIONS)
    if not supported:
        names = "photo.png or photo.jpg" if ctx.command.name == "image" else "video.mp4"
        raise click.BadParameter(f"Unknown file type: '{output}' (use a name such as {names})")
    return output


def output_option(default: Optional[str], help_text: str = "Output video path"):
    return click.option(
        "--output",
        "-o",
        default=default,
        type=click.Path(dir_okay=False, writable=True),
        callback=check_output,
        help=help_text,
    )


def resolution_option(default: str):
    return click.option(
        "--resolution",
        "-r",
        default=default,
        type=click.Choice(list(RESOLUTIONS.keys())),
        help="Video resolution (auto: same as the mosaic)",
    )


def fit_option(default: str):
    return click.option(
        "--fit",
        default=default,
        type=click.Choice(["pad", "crop", "extend"]),
        help="When image and video have different shapes: pad adds bars, crop fills the frame, "
        "extend continues the edges as mosaic",
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def print_banner(text: str) -> None:
    echo("=" * 50)
    echo(text)
    echo("=" * 50)


def create_mosaic_engine(
    input_path: str,
    pool_path: str,
    stride: int,
    aspect_ratio: Optional[str] = None,
    fit: str = "pad",
    video_size: Optional[tuple[int, int]] = None,
) -> MosaicEngine:
    """Create the mosaic engine."""
    image = read_image(input_path)
    if image is None:
        raise click.ClickException(
            f"Failed to load image: {input_path}\n"
            "The file exists but could not be read. Check that it is a valid image format."
        )

    # Bring the image to the wanted shape before it is split into tiles
    original_size = f"{image.shape[1]}x{image.shape[0]}"
    target_ratio = ASPECT_RATIOS[aspect_ratio] if aspect_ratio else None
    if video_size and fit == "extend":
        target_ratio = video_size
    if target_ratio:
        handler = AspectRatioHandler(AspectRatioConfig(target_ratio=target_ratio))
        image = handler.apply_aspect_ratio(image, stride)
    elif video_size and fit == "crop":
        image = crop_to_aspect(image, *video_size, stride)
    new_size = f"{image.shape[1]}x{image.shape[0]}"
    if new_size != original_size:
        echo(f"Image: {original_size} -> {new_size}")

    echo("Loading tile images...")
    loader = ComponentLoader(pool_path, stride)
    loader.load_components()
    echo(f"  -> {loader.component_count} images loaded")

    engine = MosaicEngine(image, loader, TileMatcher(loader.avg_colors), stride)
    echo(f"  -> {engine.total_tiles} tiles ({engine.tiles_x}x{engine.tiles_y})")
    return engine


def even_size(width: int, height: int) -> tuple[int, int]:
    """H.264 needs even dimensions."""
    return (max(2, width - width % 2), max(2, height - height % 2))


def requested_size(resolution: str) -> Optional[tuple[int, int]]:
    """Dimensions of a named resolution, None for auto."""
    return None if resolution == "auto" else get_resolution(resolution)


def video_size_for(resolution: str, engine: MosaicEngine, columns: int = 1) -> tuple[int, int]:
    """Final video dimensions; auto follows the mosaic."""
    size = requested_size(resolution)
    if size is None:
        width, height = engine.output_dimensions
        width *= columns
        scale = min(1, MAX_AUTO_SIDE / max(width, height), sqrt(MAX_AUTO_PIXELS / (width * height)))
        size = even_size(int(width * scale), int(height * scale))
        echo(f"  -> Automatic resolution: {size[0]}x{size[1]}")
    return size


def finish_video(
    generator, music: Optional[str], volume: float, title: Optional[str], title_seconds: float
) -> None:
    """Add title and audio to a generator and render its video."""
    if title:
        shorter_side = min(generator.config.width, generator.config.height)
        style = TextStyle(font_size=max(16, round(48 * shorter_side / 1080)))
        overlay = TextOverlay()
        overlay.add_title(title, "top_center", style, duration=title_seconds)
        generator.set_text_overlay(overlay)

    audio = AudioManager()
    if music:
        audio.set_background_music(music, volume=volume)
        echo(f"Music: {music}")
    generator.set_audio_manager(audio)

    echo("\nGenerating video...")
    output_path = generator.generate()

    echo()
    print_banner(f"Video saved: {output_path}")


class MosavidGroup(click.Group):
    """Reports expected failures as a short message instead of a traceback."""

    def invoke(self, ctx):
        try:
            return super().invoke(ctx)
        except (ValueError, OSError, MediaError) as error:
            logger.debug("Details:", exc_info=True)
            raise click.ClickException(str(error)) from error


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------


@click.group(cls=MosavidGroup, context_settings={"show_default": True})
@click.version_option(version=__version__, prog_name="mosavid")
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
    level = logging.ERROR if quiet else logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(format="%(levelname)s - %(message)s" if verbose else "%(message)s")
    logging.getLogger("mosavid").setLevel(level)


@cli.command()
@input_image_option
@output_option("data/satisfying.mp4")
@pool_option
@stride_option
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
@order_option
@music_option
@click.option("--sound-effects/--no-sound-effects", default=False, help="Tile placement sounds")
@title_option
@progress_option
@click.option(
    "--easing/--no-easing", default=True, help="Ease-in-out speed curve for tile placement"
)
@resolution_option("auto")
@click.option("--fps", default=30, type=click.IntRange(min=1, max=120), help="Frames per second")
@aspect_ratio_option
@fit_option("pad")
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
    fit: str,
):
    """
    Generate a satisfying/ASMR-style mosaic video.

    Tiles are placed one by one with animation.
    """
    print_banner("SATISFYING VIDEO GENERATOR")

    engine = create_mosaic_engine(
        input_path, pool, stride, aspect_ratio, fit, requested_size(resolution)
    )
    width, height = video_size_for(resolution, engine)
    seconds = engine.total_tiles / tiles_per_second + SatisfyingVideoGenerator.extra_seconds()
    echo(f"  -> about {seconds:.0f} seconds at {tiles_per_second:g} tiles per second")
    if seconds > 600:
        echo(
            f"  -> That is {seconds / 60:.0f} minutes. For a shorter video use a larger --stride "
            "or more --tiles-per-second"
        )

    generator = SatisfyingVideoGenerator(
        mosaic_engine=engine,
        config=VideoConfig(
            width=width, height=height, fps=fps, output_path=output, progress_enabled=progress
        ),
        tiles_per_second=tiles_per_second,
        animation_type=AnimationType(animation),
        placement_order=order,
        speed_easing=easing,
        sound_effects=SoundEffectManager() if sound_effects else None,
    )
    finish_video(generator, music, 0.5, title, 5.0)


@cli.command()
@input_image_option
@output_option("data/timelapse.mp4")
@pool_option
@stride_option
@click.option(
    "--duration",
    "-d",
    default=30.0,
    type=click.FloatRange(min=1.0),
    help="Video duration (seconds)",
)
@order_option
@click.option("--adaptive/--no-adaptive", default=False, help="Change the speed during the build")
@music_option
@title_option
@progress_option
@click.option(
    "--easing/--no-easing",
    default=True,
    help="With --adaptive: slow start and end (--no-easing only speeds up)",
)
@resolution_option("1080p")
@fit_option("pad")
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
    fit: str,
):
    """
    Generate a timelapse/accelerated mosaic video.

    Accelerated video that completes within the specified duration.
    """
    print_banner("TIMELAPSE VIDEO GENERATOR")

    engine = create_mosaic_engine(
        input_path, pool, stride, fit=fit, video_size=requested_size(resolution)
    )
    width, height = video_size_for(resolution, engine)
    config = VideoConfig(width=width, height=height, output_path=output, progress_enabled=progress)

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
    finish_video(generator, music, 0.5, title, 3.0)


@cli.command()
@input_image_option
@output_option("data/comparison.mp4")
@pool_option
@stride_option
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
@music_option
@title_option
@resolution_option("1080p")
@fit_option("pad")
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
    fit: str,
):
    """
    Generate a before-after comparison video.

    Shows the original and mosaic images with transitions or side by side.
    """
    print_banner("COMPARISON VIDEO GENERATOR")

    side_by_side = style == "side_by_side"
    shape = requested_size(resolution)
    if side_by_side and shape:
        shape = (shape[0] // 2, shape[1])  # Each image gets one half
    engine = create_mosaic_engine(input_path, pool, stride, fit=fit, video_size=shape)
    width, height = video_size_for(resolution, engine, columns=2 if side_by_side else 1)
    config = VideoConfig(width=width, height=height, output_path=output)

    if side_by_side:
        generator = SideBySideGenerator(mosaic_engine=engine, config=config, duration=hold_time * 2)
    else:
        generator = ComparisonVideoGenerator(
            mosaic_engine=engine,
            config=config,
            comparison_style=style,
            hold_duration=hold_time,
            transition_duration=transition_time,
        )
    finish_video(generator, music, 0.5, title, hold_time)


@cli.command()
@input_image_option
@output_option(None, "Output video path (default: data/<image>_<preset>.mp4)")
@pool_option
@click.option(
    "--preset",
    "-P",
    "preset_name",
    required=True,
    type=click.Choice(list(PRESETS.keys())),
    help="Video preset",
)
@music_option
@title_option
@fit_option("crop")
def preset(
    input_path: str,
    output: Optional[str],
    pool: str,
    preset_name: str,
    music: Optional[str],
    title: Optional[str],
    fit: str,
):
    """
    Generate a video using a preset.

    Presets contain optimized settings. The speed adapts to the image, so that the
    video stays inside the duration of the preset.
    """
    print_banner("PRESET VIDEO GENERATOR")

    p = PRESETS[preset_name]
    echo(f"Preset: {p.name}")
    echo(f"  -> {p.description}")

    if output is None:
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        output = f"data/{base_name}_{preset_name}.mp4"

    engine = create_mosaic_engine(input_path, pool, p.stride, fit=fit, video_size=p.resolution)

    extra_seconds = SatisfyingVideoGenerator.extra_seconds(p.include_intro, p.include_outro)
    speed = p.speed_for(engine.total_tiles, extra_seconds)
    seconds = engine.total_tiles / speed + extra_seconds
    echo(f"  -> about {seconds:.0f} seconds at {speed:.1f} tiles per second")

    generator = SatisfyingVideoGenerator(
        mosaic_engine=engine,
        config=VideoConfig(
            width=p.resolution[0],
            height=p.resolution[1],
            fps=p.fps,
            output_path=output,
            progress_enabled=p.include_progress,
        ),
        tiles_per_second=speed,
        animation_type=AnimationType(p.animation),
        placement_order=p.placement_order,
        intro=p.include_intro,
        outro=p.include_outro,
        sound_effects=SoundEffectManager() if p.include_sound_effects else None,
    )
    finish_video(generator, music, p.background_music_volume, title, 3.0)


@cli.command()
def list_options():
    """List available options."""
    print_banner("AVAILABLE OPTIONS")

    click.echo("\n[PRESETS]")
    for name, p in PRESETS.items():
        click.echo(f"  {name}: {p.description}")

    click.echo("\n[RESOLUTIONS]")
    for name, (w, h) in RESOLUTIONS.items():
        click.echo(f"  {name}: {w}x{h}" if w else f"  {name}: same as the mosaic")

    click.echo("\n[ANIMATIONS]")
    for anim in ANIMATION_TYPES:
        click.echo(f"  {anim}")

    click.echo("\n[PLACEMENT ORDERS]")
    for order in PLACEMENT_ORDERS:
        click.echo(f"  {order}")


@cli.command()
@input_image_option
@output_option("data/quick_test.mp4")
@pool_option
def quick_test(input_path: str, output: str, pool: str):
    """
    Generate a quick, low-resolution test video (8 seconds).

    Use this to verify that the settings are working correctly.
    """
    echo("Generating quick test video...")

    engine = create_mosaic_engine(input_path, pool, stride=30)
    generator = FastSatisfyingGenerator(
        mosaic_engine=engine,
        config=VideoConfig(width=640, height=360, fps=15, output_path=output),
        duration_seconds=8.0,
    )
    echo(f"Test video: {generator.generate()}")


@cli.command()
@input_image_option
@output_option("data/mosaic.png", "Output image path")
@pool_option
@stride_option
@aspect_ratio_option
def image(input_path: str, output: str, pool: str, stride: int, aspect_ratio: Optional[str]):
    """Generate a static mosaic image (no video)."""
    print_banner("MOSAIC IMAGE GENERATOR")

    engine = create_mosaic_engine(input_path, pool, stride, aspect_ratio)

    echo("\nGenerating mosaic...")
    mosaic = engine.generate_mosaic()

    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
    write_image(output, mosaic)

    echo(f"\nImage saved: {output}")
    echo(f"  -> {mosaic.shape[1]}x{mosaic.shape[0]} pixels")


@cli.command()
@click.option(
    "--input",
    "-i",
    "input_path",
    required=True,
    is_eager=True,
    type=EXISTING_FILE,
    help="Input video path",
)
@output_option("data/video_mosaic.mp4")
@pool_option
@stride_option
@click.option(
    "--overlay-ratio",
    default=0.0,
    type=click.FloatRange(min=0.0, max=0.5),
    help="Show original in corner (0=off, 0.2=20% of frame)",
)
def video(input_path: str, output: str, pool: str, stride: int, overlay_ratio: float):
    """Generate a mosaic video from a video file (keeps frame rate and sound)."""
    print_banner("VIDEO-TO-VIDEO MOSAIC GENERATOR")

    capture = cv2.VideoCapture(input_path)
    ret, frame = capture.read()
    # Denominators up to 1001 keep rates such as 30000/1001 (29.97) exact. Recordings with a
    # varying rate can report much more than any screen shows.
    fps = min(Fraction(capture.get(cv2.CAP_PROP_FPS) or 30).limit_denominator(1001), 120)
    total_frames = max(0, int(capture.get(cv2.CAP_PROP_FRAME_COUNT)))
    capture.release()
    if not ret:
        raise click.ClickException(f"Failed to read video: {input_path}")

    height, width = frame.shape[:2]
    echo(f"Input: {width}x{height} @ {float(fps):.2f}fps, {total_frames} frames")

    echo("Loading tile images...")
    loader = ComponentLoader(pool, stride)
    loader.load_components()
    echo(f"  -> {loader.component_count} images loaded")

    engine = MosaicEngine(frame, loader, TileMatcher(loader.avg_colors), stride)
    mosaic_w, mosaic_h = engine.output_dimensions
    out_w, out_h = even_size(mosaic_w, mosaic_h)
    echo(f"  -> Output: {out_w}x{out_h} ({engine.tiles_x}x{engine.tiles_y} tiles)")

    overlay_w, overlay_h = int(mosaic_w * overlay_ratio), int(mosaic_h * overlay_ratio)

    def add_sound(video_path: str, _: float) -> None:
        copy_audio(input_path, video_path)

    echo("\nProcessing frames...")
    with (
        VideoWriter(output, out_w, out_h, fps, add_sound) as writer,
        progress_bar(total=total_frames or None, desc="Processing") as pbar,
    ):
        for frame in read_frames(input_path, width, height, fps):
            mosaic = engine.mosaic_from_frame(frame)
            if overlay_w and overlay_h:
                corner = cv2.resize(
                    frame[:mosaic_h, :mosaic_w],
                    (overlay_w, overlay_h),
                    interpolation=cv2.INTER_AREA,
                )
                mosaic[mosaic_h - overlay_h :, mosaic_w - overlay_w :] = corner
            writer.write(fit_frame(mosaic, out_w, out_h))
            pbar.update(1)

    echo(f"\nVideo saved: {output}")
