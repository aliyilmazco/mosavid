"""
Text Overlay - Adding text on video
"""

from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


@dataclass
class TextStyle:
    """Text style definition."""

    font_path: Optional[str] = None
    font_size: int = 48
    color: tuple[int, int, int] = (255, 255, 255)  # RGB
    background_color: Optional[tuple[int, int, int, int]] = None  # RGBA
    padding: int = 10
    shadow: bool = True
    shadow_color: tuple[int, int, int] = (0, 0, 0)
    shadow_offset: tuple[int, int] = (2, 2)
    bold: bool = False


@dataclass
class TextEntry:
    """A single text entry."""

    text: str
    position: str  # 'top_center', 'bottom_center', 'top_left', etc.
    style: TextStyle
    start_time: float
    end_time: Optional[float]


class TextOverlay:
    """Class that adds text on video."""

    def __init__(self, default_style: Optional[TextStyle] = None):
        """
        Args:
            default_style: Default text style
        """
        self.default_style = default_style or TextStyle()
        self.entries: list[TextEntry] = []

    def add_title(
        self,
        text: str,
        position: str = "top_center",
        style: Optional[TextStyle] = None,
        start_time: float = 0.0,
        duration: Optional[float] = None,
    ) -> None:
        """
        Add title.

        Args:
            text: Title text
            position: Position ('top_center', 'bottom_center', 'top_left', etc.)
            style: Text style
            start_time: Start time (seconds)
            duration: Duration (seconds), None for until end of video
        """
        end_time = start_time + duration if duration else None
        entry = TextEntry(
            text=text,
            position=position,
            style=style or self.default_style,
            start_time=start_time,
            end_time=end_time,
        )
        self.entries.append(entry)

    def add_subtitle(
        self, text: str, start_time: float, duration: float, style: Optional[TextStyle] = None
    ) -> None:
        """Add subtitle."""
        subtitle_style = style or TextStyle(font_size=32, background_color=(0, 0, 0, 180))
        self.add_title(text, "bottom_center", subtitle_style, start_time, duration)

    def add_step_explanation(
        self, step_number: int, text: str, start_time: float, duration: float
    ) -> None:
        """Add step explanation."""
        full_text = f"Step {step_number}: {text}"
        step_style = TextStyle(
            font_size=36, color=(255, 255, 255), background_color=(0, 0, 0, 200), padding=15
        )
        self.add_title(full_text, "top_left", step_style, start_time, duration)

    def _get_font(self, style: TextStyle) -> ImageFont.FreeTypeFont:
        """Get font object."""
        try:
            if style.font_path:
                return ImageFont.truetype(style.font_path, style.font_size)
            else:
                # Try system font
                try:
                    return ImageFont.truetype(
                        "/System/Library/Fonts/Helvetica.ttc", style.font_size
                    )
                except OSError:
                    try:
                        return ImageFont.truetype("arial.ttf", style.font_size)
                    except OSError:
                        return ImageFont.load_default()
        except (OSError, AttributeError, ValueError):
            return ImageFont.load_default()

    def _calculate_position(
        self, position: str, text_size: tuple[int, int], frame_size: tuple[int, int], padding: int
    ) -> tuple[int, int]:
        """Calculate text position."""
        text_w, text_h = text_size
        frame_w, frame_h = frame_size

        positions = {
            "top_left": (padding, padding),
            "top_center": ((frame_w - text_w) // 2, padding),
            "top_right": (frame_w - text_w - padding, padding),
            "center": ((frame_w - text_w) // 2, (frame_h - text_h) // 2),
            "bottom_left": (padding, frame_h - text_h - padding),
            "bottom_center": ((frame_w - text_w) // 2, frame_h - text_h - padding),
            "bottom_right": (frame_w - text_w - padding, frame_h - text_h - padding),
        }

        return positions.get(position, positions["top_center"])

    def render_on_frame(self, frame: np.ndarray, current_time: float) -> np.ndarray:
        """
        Render active texts on frame.

        Args:
            frame: BGR frame
            current_time: Current time (seconds)

        Returns:
            Frame with text added
        """
        # Filter active texts
        active_entries = [
            e
            for e in self.entries
            if e.start_time <= current_time and (e.end_time is None or current_time < e.end_time)
        ]

        if not active_entries:
            return frame

        # BGR -> RGB conversion
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(frame_rgb)
        draw = ImageDraw.Draw(pil_image, "RGBA")

        frame_h, frame_w = frame.shape[:2]

        for entry in active_entries:
            font = self._get_font(entry.style)

            # Calculate text size
            bbox = draw.textbbox((0, 0), entry.text, font=font)
            text_w = bbox[2] - bbox[0]
            text_h = bbox[3] - bbox[1]

            # Size including padding
            total_w = text_w + entry.style.padding * 2
            total_h = text_h + entry.style.padding * 2

            # Calculate position
            x, y = self._calculate_position(
                entry.position, (total_w, total_h), (frame_w, frame_h), entry.style.padding
            )

            # Draw background
            if entry.style.background_color:
                draw.rectangle([x, y, x + total_w, y + total_h], fill=entry.style.background_color)

            text_x = x + entry.style.padding
            text_y = y + entry.style.padding

            # Draw shadow
            if entry.style.shadow:
                shadow_x = text_x + entry.style.shadow_offset[0]
                shadow_y = text_y + entry.style.shadow_offset[1]
                draw.text(
                    (shadow_x, shadow_y), entry.text, font=font, fill=entry.style.shadow_color
                )

            # Draw text
            draw.text((text_x, text_y), entry.text, font=font, fill=entry.style.color)

        # RGB -> BGR conversion
        result = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
        return result

    def clear(self) -> None:
        """Clear all texts."""
        self.entries.clear()
