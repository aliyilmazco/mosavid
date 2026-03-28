"""
Settings - Default settings and constants
"""

from dataclasses import dataclass


@dataclass
class Settings:
    """Application settings."""

    # Video settings
    default_resolution: tuple[int, int] = (1920, 1080)
    default_fps: int = 30
    default_codec: str = "mp4v"

    # Mosaic settings
    default_stride: int = 10
    default_pool: str = "face"

    # Animation settings
    default_tiles_per_second: float = 5.0
    default_animation: str = "drop_in"
    default_animation_frames: int = 6

    # Audio settings
    default_music_volume: float = 0.5
    default_fade_duration: float = 2.0

    # Transition settings
    default_hold_duration: float = 3.0
    default_transition_duration: float = 2.0

    # File paths
    output_directory: str = "data"
    assets_directory: str = "assets"
    sounds_directory: str = "assets/sounds"
    music_directory: str = "assets/music"
    fonts_directory: str = "assets/fonts"


# Default settings instance
DEFAULT_SETTINGS = Settings()


# Resolution presets
RESOLUTIONS = {
    "auto": (0, 0),  # Automatic based on input image
    "360p": (640, 360),
    "480p": (854, 480),
    "720p": (1280, 720),
    "1080p": (1920, 1080),
    "1440p": (2560, 1440),
    "4k": (3840, 2160),
    "shorts": (1080, 1920),  # Vertical (9:16)
    "square": (1080, 1080),  # Square (1:1)
}


# Animation types
ANIMATION_TYPES = ["none", "drop_in", "fade_in", "slide_in", "pop", "scale_up", "rotate_in"]


# Placement orders
PLACEMENT_ORDERS = ["row_by_row", "column_by_column", "random", "spiral", "center_out", "diagonal"]


# Transition styles
TRANSITION_STYLES = ["wipe", "fade", "slide", "dissolve", "slider"]


def get_resolution(name: str) -> tuple[int, int]:
    """Get dimensions by resolution name."""
    return RESOLUTIONS.get(name.lower(), RESOLUTIONS["1080p"])


def validate_stride(stride: int, image_width: int, image_height: int) -> int:
    """Validate and adjust the stride value."""
    min_stride = 5
    max_stride = min(image_width, image_height) // 10

    if stride < min_stride:
        return min_stride
    if stride > max_stride:
        return max_stride
    return stride
