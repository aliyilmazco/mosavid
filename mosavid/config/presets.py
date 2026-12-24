"""
Presets - Video generation presets
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class VideoPreset:
    """Video generation preset."""

    name: str
    description: str

    # Video settings
    resolution: tuple[int, int]
    fps: int

    # Mosaic settings
    stride: int
    tiles_per_second: float

    # Effect settings
    animation: str
    placement_order: str

    # Features
    include_intro: bool
    include_outro: bool
    include_progress: bool
    include_sound_effects: bool

    # Audio settings
    background_music_volume: float

    # Duration targets (seconds)
    min_duration: int
    max_duration: int

    def speed_for(self, total_tiles: int, extra_seconds: float = 0.0) -> float:
        """
        Tiles per second that keep the video inside the promised duration.

        Uses tiles_per_second when that already fits.

        Args:
            total_tiles: Number of tiles in the mosaic
            extra_seconds: Video time that is not spent on placing tiles
        """
        # Half a second of reserve for the last animation: platforms reject 60.1 seconds
        slowest = total_tiles / (self.max_duration - extra_seconds - 0.5)
        fastest = total_tiles / max(self.min_duration - extra_seconds, 1.0)
        return min(max(self.tiles_per_second, slowest), fastest)


# Ready-made presets
PRESETS: dict[str, VideoPreset] = {
    "short": VideoPreset(
        name="Short",
        description="Vertical short video (15-60 seconds)",
        resolution=(1080, 1920),
        fps=30,
        stride=15,
        tiles_per_second=10.0,
        animation="pop",
        placement_order="random",
        include_intro=False,
        include_outro=False,
        include_progress=False,
        include_sound_effects=True,
        background_music_volume=0.3,
        min_duration=15,
        max_duration=60,
    ),
    "standard": VideoPreset(
        name="Standard",
        description="Standard landscape video (1-3 minutes)",
        resolution=(1920, 1080),
        fps=30,
        stride=10,
        tiles_per_second=5.0,
        animation="drop_in",
        placement_order="row_by_row",
        include_intro=True,
        include_outro=True,
        include_progress=False,
        include_sound_effects=True,
        background_music_volume=0.5,
        min_duration=60,
        max_duration=180,
    ),
    "satisfying": VideoPreset(
        name="Satisfying",
        description="ASMR/Satisfying style slow video",
        resolution=(1920, 1080),
        fps=30,
        stride=12,
        tiles_per_second=3.0,
        animation="fade_in",
        placement_order="spiral",
        include_intro=True,
        include_outro=True,
        include_progress=False,
        include_sound_effects=True,
        background_music_volume=0.4,
        min_duration=180,
        max_duration=600,
    ),
    "timelapse": VideoPreset(
        name="Timelapse",
        description="Fast timelapse video (30-60 seconds)",
        resolution=(1920, 1080),
        fps=30,
        stride=8,
        tiles_per_second=50.0,
        animation="none",
        placement_order="row_by_row",
        include_intro=False,
        include_outro=True,
        include_progress=False,
        include_sound_effects=False,
        background_music_volume=0.6,
        min_duration=30,
        max_duration=60,
    ),
    "instagram_reel": VideoPreset(
        name="Instagram Reel",
        description="Vertical video for Instagram Reels",
        resolution=(1080, 1920),
        fps=30,
        stride=12,
        tiles_per_second=8.0,
        animation="pop",
        placement_order="center_out",
        include_intro=False,
        include_outro=False,
        include_progress=False,
        include_sound_effects=True,
        background_music_volume=0.4,
        min_duration=15,
        max_duration=90,
    ),
    "tiktok": VideoPreset(
        name="TikTok",
        description="Fast vertical video for TikTok",
        resolution=(1080, 1920),
        fps=30,
        stride=15,
        tiles_per_second=15.0,
        animation="slide_in",
        placement_order="random",
        include_intro=False,
        include_outro=False,
        include_progress=False,
        include_sound_effects=True,
        background_music_volume=0.3,
        min_duration=10,
        max_duration=60,
    ),
    "4k_showcase": VideoPreset(
        name="4K Showcase",
        description="High quality 4K video",
        resolution=(3840, 2160),
        fps=60,
        stride=8,
        tiles_per_second=4.0,
        animation="fade_in",
        placement_order="row_by_row",
        include_intro=True,
        include_outro=True,
        include_progress=False,
        include_sound_effects=True,
        background_music_volume=0.5,
        min_duration=120,
        max_duration=300,
    ),
    "quick_demo": VideoPreset(
        name="Quick Demo",
        description="Quick demo video (for testing)",
        resolution=(1280, 720),
        fps=30,
        stride=20,
        tiles_per_second=20.0,
        animation="none",
        placement_order="row_by_row",
        include_intro=False,
        include_outro=False,
        include_progress=False,
        include_sound_effects=False,
        background_music_volume=0.5,
        min_duration=5,
        max_duration=30,
    ),
}


def get_preset(name: str) -> Optional[VideoPreset]:
    """
    Get a preset by name.

    Args:
        name: Preset name

    Returns:
        VideoPreset or None
    """
    return PRESETS.get(name.lower())


def list_presets() -> dict[str, str]:
    """List all presets."""
    return {name: preset.description for name, preset in PRESETS.items()}


def get_preset_for_duration(target_duration: int) -> VideoPreset:
    """
    Find a preset suitable for the target duration.

    Args:
        target_duration: Target duration (seconds)

    Returns:
        The most suitable preset
    """
    for _name, preset in PRESETS.items():
        if preset.min_duration <= target_duration <= preset.max_duration:
            return preset

    # Default
    return PRESETS["standard"]
