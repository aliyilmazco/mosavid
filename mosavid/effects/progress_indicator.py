"""
Progress Indicator - Modern progress bar and indicators
"""

from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np


@dataclass
class ProgressStyle:
    """Progress indicator style."""

    # Gradient colors (BGR)
    gradient_start: tuple[int, int, int] = (255, 100, 50)  # Orange
    gradient_end: tuple[int, int, int] = (255, 50, 150)  # Pink
    background_color: tuple[int, int, int] = (40, 40, 40)
    text_color: tuple[int, int, int] = (255, 255, 255)
    shadow_color: tuple[int, int, int] = (20, 20, 20)

    # Dimensions
    height: int = 24
    margin: int = 20
    border_radius: int = 12

    # Features
    show_percentage: bool = True
    show_tiles_count: bool = True
    show_glow: bool = True
    show_shine: bool = True
    auto_scale: bool = True
    show_eta: bool = True  # Estimated time remaining
    show_elapsed: bool = True  # Elapsed time
    show_speed: bool = True  # Tiles/second

    # Theme presets
    theme: str = "modern"  # 'modern', 'neon', 'minimal', 'glass'


class ProgressIndicator:
    """Modern video progress indicator."""

    # Theme colors
    THEMES = {
        "modern": {
            "gradient_start": (255, 100, 50),  # Orange
            "gradient_end": (255, 50, 150),  # Pink
            "background": (40, 40, 40),
            "glow": (255, 100, 100),
        },
        "neon": {
            "gradient_start": (0, 255, 100),  # Neon green
            "gradient_end": (255, 255, 0),  # Neon yellow
            "background": (20, 20, 30),
            "glow": (100, 255, 100),
        },
        "ocean": {
            "gradient_start": (255, 200, 50),  # Light blue
            "gradient_end": (255, 100, 100),  # Purple
            "background": (50, 40, 40),
            "glow": (255, 150, 100),
        },
        "minimal": {
            "gradient_start": (200, 200, 200),  # Light gray
            "gradient_end": (255, 255, 255),  # White
            "background": (60, 60, 60),
            "glow": (220, 220, 220),
        },
        "fire": {
            "gradient_start": (0, 100, 255),  # Red
            "gradient_end": (0, 200, 255),  # Orange
            "background": (30, 30, 40),
            "glow": (50, 150, 255),
        },
        "glass": {
            "gradient_start": (255, 220, 200),
            "gradient_end": (255, 200, 180),
            "background": (80, 80, 80),
            "glow": (255, 240, 230),
        },
    }

    def __init__(
        self, total_tiles: int, style: Optional[ProgressStyle] = None, position: str = "bottom"
    ):
        self.total_tiles = total_tiles
        self.style = style or ProgressStyle()
        self.position = position

        # Time tracking
        self.start_time: Optional[float] = None
        self.last_tile = 0
        self.speed_samples: list[float] = []
        self.last_speed_update = 0.0

        # Apply theme
        self._apply_theme()

    def _apply_theme(self):
        """Apply theme colors."""
        theme = self.THEMES.get(self.style.theme, self.THEMES["modern"])
        self.gradient_start = theme["gradient_start"]
        self.gradient_end = theme["gradient_end"]
        self.background = theme["background"]
        self.glow_color = theme["glow"]

    def get_progress_percentage(self, current_tile: int) -> float:
        if self.total_tiles == 0:
            return 0.0
        return (current_tile / self.total_tiles) * 100

    def _format_time(self, seconds: float) -> str:
        """Format duration (HH:MM:SS or MM:SS)."""
        if seconds < 0:
            return "--:--"
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        if hours > 0:
            return f"{hours}:{minutes:02d}:{secs:02d}"
        return f"{minutes}:{secs:02d}"

    def _get_time_stats(self, current_tile: int, current_time: float) -> tuple[float, float, float]:
        """Calculate time statistics in video time: (elapsed, eta, speed)."""

        # Start on first tile
        if self.start_time is None:
            self.start_time = current_time
            self.last_tile = current_tile
            self.last_speed_update = current_time
            return (0.0, 0.0, 0.0)

        elapsed = current_time - self.start_time

        # Calculate speed (tiles/second)
        tiles_done = current_tile - self.last_tile
        time_delta = current_time - self.last_speed_update

        if time_delta >= 0.5 and tiles_done > 0:  # Update every 0.5 seconds
            instant_speed = tiles_done / time_delta
            self.speed_samples.append(instant_speed)
            # Keep last 10 samples
            if len(self.speed_samples) > 10:
                self.speed_samples.pop(0)
            self.last_tile = current_tile
            self.last_speed_update = current_time

        # Average speed
        avg_speed = sum(self.speed_samples) / len(self.speed_samples) if self.speed_samples else 0

        # Calculate ETA
        remaining_tiles = self.total_tiles - current_tile
        eta = remaining_tiles / avg_speed if avg_speed > 0 else 0

        return (elapsed, eta, avg_speed)

    def _create_gradient(self, width: int, height: int) -> np.ndarray:
        """Create horizontal gradient."""
        gradient = np.zeros((height, width, 3), dtype=np.uint8)

        for x in range(width):
            ratio = x / max(width - 1, 1)
            color = [
                int(
                    self.gradient_start[i] + (self.gradient_end[i] - self.gradient_start[i]) * ratio
                )
                for i in range(3)
            ]
            gradient[:, x] = color

        return gradient

    def _draw_rounded_rect(
        self,
        img: np.ndarray,
        pt1: tuple[int, int],
        pt2: tuple[int, int],
        color: tuple[int, int, int],
        radius: int,
        fill: bool = True,
    ) -> np.ndarray:
        """Draw rounded rectangle."""
        x1, y1 = pt1
        x2, y2 = pt2

        # Clamp radius
        radius = min(radius, (x2 - x1) // 2, (y2 - y1) // 2)

        if radius <= 0:
            if fill:
                cv2.rectangle(img, pt1, pt2, color, -1)
            else:
                cv2.rectangle(img, pt1, pt2, color, 2)
            return img

        # Corner circles and rectangles
        if fill:
            # Top and bottom rectangles
            cv2.rectangle(img, (x1 + radius, y1), (x2 - radius, y2), color, -1)
            # Left and right rectangles
            cv2.rectangle(img, (x1, y1 + radius), (x2, y2 - radius), color, -1)

            # Corner circles
            cv2.circle(img, (x1 + radius, y1 + radius), radius, color, -1)
            cv2.circle(img, (x2 - radius, y1 + radius), radius, color, -1)
            cv2.circle(img, (x1 + radius, y2 - radius), radius, color, -1)
            cv2.circle(img, (x2 - radius, y2 - radius), radius, color, -1)

        return img

    def _add_glow(
        self, img: np.ndarray, x: int, y: int, width: int, height: int, intensity: float = 0.3
    ) -> np.ndarray:
        """Add glow effect."""
        # Create glow overlay
        overlay = img.copy()

        # Bright line at top
        glow_height = max(2, height // 4)
        glow_rect = np.zeros((glow_height, width, 3), dtype=np.uint8)
        glow_rect[:] = (255, 255, 255)

        # Alpha blend
        roi = overlay[y + 2 : y + 2 + glow_height, x : x + width]
        if roi.shape[0] > 0 and roi.shape[1] > 0:
            cv2.addWeighted(
                roi, 1 - intensity, glow_rect[: roi.shape[0], : roi.shape[1]], intensity, 0, roi
            )

        return overlay

    def _add_shine(
        self, img: np.ndarray, x: int, y: int, filled_width: int, height: int
    ) -> np.ndarray:
        """Add shine effect."""
        if filled_width < 10:
            return img

        overlay = img.copy()

        # Thin white line at top
        shine_y = y + 3
        shine_height = max(1, height // 6)

        for i in range(shine_height):
            cv2.line(
                overlay,
                (x + 3, shine_y + i),
                (x + filled_width - 3, shine_y + i),
                (255, 255, 255),
                1,
            )

        cv2.addWeighted(overlay, 0.5, img, 0.5, 0, img)
        return img

    def render_on_frame(
        self, frame: np.ndarray, current_tile: int, current_time: float = 0.0
    ) -> np.ndarray:
        """Render modern progress bar."""
        result = frame.copy()
        h, w = frame.shape[:2]
        style = self.style

        # Auto scaling
        if style.auto_scale:
            scale_factor = min(w, h) / 1080.0
            bar_height = max(12, int(style.height * scale_factor))
            margin = max(8, int(style.margin * scale_factor))
            radius = max(4, int(style.border_radius * scale_factor))
            font_scale = max(0.3, 0.55 * scale_factor)
        else:
            bar_height = style.height
            margin = style.margin
            radius = style.border_radius
            font_scale = 0.55

        # Bar dimensions
        bar_width = w - (margin * 2)

        # Y position
        bar_y = h - margin - bar_height if self.position == "bottom" else margin

        bar_x = margin

        # Calculate progress
        progress = current_tile / self.total_tiles
        filled_width = int(bar_width * progress)

        # 1. Shadow
        shadow_offset = max(2, int(3 * scale_factor)) if style.auto_scale else 3
        self._draw_rounded_rect(
            result,
            (bar_x + shadow_offset, bar_y + shadow_offset),
            (bar_x + bar_width + shadow_offset, bar_y + bar_height + shadow_offset),
            style.shadow_color,
            radius,
        )

        # 2. Background
        self._draw_rounded_rect(
            result, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), self.background, radius
        )

        # 3. Progress bar (with gradient)
        if filled_width > radius * 2:
            # Create gradient
            gradient = self._create_gradient(filled_width, bar_height)

            # Create mask (rounded corners)
            mask = np.zeros((bar_height, filled_width), dtype=np.uint8)
            temp = np.zeros((bar_height, filled_width, 3), dtype=np.uint8)
            self._draw_rounded_rect(
                temp, (0, 0), (filled_width - 1, bar_height - 1), (255, 255, 255), radius
            )
            mask = cv2.cvtColor(temp, cv2.COLOR_BGR2GRAY)

            # Get ROI
            roi = result[bar_y : bar_y + bar_height, bar_x : bar_x + filled_width]

            if roi.shape[0] == gradient.shape[0] and roi.shape[1] == gradient.shape[1]:
                # Apply gradient with mask
                mask_3ch = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR) / 255.0
                blended = (gradient * mask_3ch + roi * (1 - mask_3ch)).astype(np.uint8)
                result[bar_y : bar_y + bar_height, bar_x : bar_x + filled_width] = blended

        elif filled_width > 0:
            # Simple rectangle for small progress
            cv2.rectangle(
                result,
                (bar_x, bar_y),
                (bar_x + filled_width, bar_y + bar_height),
                self.gradient_start,
                -1,
            )

        # 4. Shine effect
        if style.show_shine and filled_width > 10:
            result = self._add_shine(result, bar_x, bar_y, filled_width, bar_height)

        # 5. Thin border
        self._draw_rounded_rect_outline(
            result, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), (80, 80, 80), radius, 1
        )

        # 6. Time statistics
        elapsed, eta, speed = self._get_time_stats(current_tile, current_time)

        # 7. Main text line (percentage and tile count)
        main_parts = []
        if style.show_percentage:
            main_parts.append(f"{progress * 100:.1f}%")
        if style.show_tiles_count:
            main_parts.append(f"{current_tile:,}/{self.total_tiles:,}")

        # 8. Sub text line (duration and speed info)
        sub_parts = []
        if style.show_elapsed and elapsed > 0:
            sub_parts.append(f"Elapsed: {self._format_time(elapsed)}")
        if style.show_eta and eta > 0:
            sub_parts.append(f"ETA: {self._format_time(eta)}")
        if style.show_speed and speed > 0:
            sub_parts.append(f"{speed:.1f} tiles/s")

        font = cv2.FONT_HERSHEY_SIMPLEX
        thickness = max(1, int(font_scale * 2.5))

        # Main text (top)
        if main_parts:
            main_text = "  |  ".join(main_parts)
            (main_w, main_h), _ = cv2.getTextSize(main_text, font, font_scale, thickness)

            # Sub text (bottom, smaller)
            sub_font_scale = font_scale * 0.85
            sub_thickness = max(1, int(sub_font_scale * 2))
            sub_text = "   ".join(sub_parts) if sub_parts else ""
            (sub_w, sub_h), _ = (
                cv2.getTextSize(sub_text, font, sub_font_scale, sub_thickness)
                if sub_text
                else ((0, 0), 0)
            )

            total_text_h = main_h + (sub_h + 5 if sub_text else 0)
            max_text_w = max(main_w, sub_w)

            # Positions
            padding = max(6, int(8 * scale_factor)) if style.auto_scale else 8
            text_box_y = bar_y - total_text_h - padding * 2 - 5
            text_box_x = bar_x + (bar_width - max_text_w) // 2 - padding

            # Text background (semi-transparent)
            overlay = result.copy()
            cv2.rectangle(
                overlay,
                (text_box_x, text_box_y),
                (text_box_x + max_text_w + padding * 2, bar_y - 5),
                (20, 20, 20),
                -1,
            )
            cv2.addWeighted(overlay, 0.75, result, 0.25, 0, result)

            # Main text
            main_x = bar_x + (bar_width - main_w) // 2
            main_y = text_box_y + padding + main_h

            # Shadow
            cv2.putText(
                result,
                main_text,
                (main_x + 1, main_y + 1),
                font,
                font_scale,
                (0, 0, 0),
                thickness + 1,
                cv2.LINE_AA,
            )
            # Main
            cv2.putText(
                result,
                main_text,
                (main_x, main_y),
                font,
                font_scale,
                style.text_color,
                thickness,
                cv2.LINE_AA,
            )

            # Sub text
            if sub_text:
                sub_x = bar_x + (bar_width - sub_w) // 2
                sub_y = main_y + sub_h + 5

                # Shadow
                cv2.putText(
                    result,
                    sub_text,
                    (sub_x + 1, sub_y + 1),
                    font,
                    sub_font_scale,
                    (0, 0, 0),
                    sub_thickness + 1,
                    cv2.LINE_AA,
                )
                # Main (light gray)
                cv2.putText(
                    result,
                    sub_text,
                    (sub_x, sub_y),
                    font,
                    sub_font_scale,
                    (200, 200, 200),
                    sub_thickness,
                    cv2.LINE_AA,
                )

        return result

    def _draw_rounded_rect_outline(
        self,
        img: np.ndarray,
        pt1: tuple[int, int],
        pt2: tuple[int, int],
        color: tuple[int, int, int],
        radius: int,
        thickness: int = 2,
    ) -> np.ndarray:
        """Draw rounded rectangle outline."""
        x1, y1 = pt1
        x2, y2 = pt2

        radius = min(radius, (x2 - x1) // 2, (y2 - y1) // 2)

        if radius <= 0:
            cv2.rectangle(img, pt1, pt2, color, thickness)
            return img

        # Top line
        cv2.line(img, (x1 + radius, y1), (x2 - radius, y1), color, thickness)
        # Bottom line
        cv2.line(img, (x1 + radius, y2), (x2 - radius, y2), color, thickness)
        # Left line
        cv2.line(img, (x1, y1 + radius), (x1, y2 - radius), color, thickness)
        # Right line
        cv2.line(img, (x2, y1 + radius), (x2, y2 - radius), color, thickness)

        # Corner arcs
        cv2.ellipse(img, (x1 + radius, y1 + radius), (radius, radius), 180, 0, 90, color, thickness)
        cv2.ellipse(img, (x2 - radius, y1 + radius), (radius, radius), 270, 0, 90, color, thickness)
        cv2.ellipse(img, (x1 + radius, y2 - radius), (radius, radius), 90, 0, 90, color, thickness)
        cv2.ellipse(img, (x2 - radius, y2 - radius), (radius, radius), 0, 0, 90, color, thickness)

        return img

    def render_circular(
        self, frame: np.ndarray, current_tile: int, position: str = "top_right"
    ) -> np.ndarray:
        """Modern circular progress indicator."""
        result = frame.copy()
        h, w = frame.shape[:2]

        # Auto scaling
        scale = min(w, h) / 1080.0 if self.style.auto_scale else 1.0
        radius = max(20, int(45 * scale))
        thickness = max(4, int(10 * scale))
        margin = max(10, int(25 * scale))
        font_scale = max(0.3, 0.6 * scale)

        # Position
        positions = {
            "top_right": (w - radius - margin, radius + margin),
            "top_left": (radius + margin, radius + margin),
            "bottom_right": (w - radius - margin, h - radius - margin),
            "bottom_left": (radius + margin, h - radius - margin),
        }
        center = positions.get(position, positions["top_right"])

        progress = current_tile / self.total_tiles
        angle = int(360 * progress)

        # Shadow
        cv2.circle(
            result, (center[0] + 2, center[1] + 2), radius, self.style.shadow_color, thickness
        )

        # Background ring
        cv2.circle(result, center, radius, self.background, thickness)

        # Progress arc (multiple draws for gradient effect)
        if angle > 0:
            for i in range(angle):
                ratio = i / 360.0
                color = [
                    int(
                        self.gradient_start[j]
                        + (self.gradient_end[j] - self.gradient_start[j]) * ratio
                    )
                    for j in range(3)
                ]
                cv2.ellipse(
                    result, center, (radius, radius), -90, i, i + 2, tuple(color), thickness
                )

        # Inner shadow (for depth)
        cv2.circle(result, center, radius - thickness // 2, (50, 50, 50), 2)

        # Percentage text
        if self.style.show_percentage:
            text = f"{int(progress * 100)}%"
            font = cv2.FONT_HERSHEY_SIMPLEX
            text_thickness = max(1, int(font_scale * 2.5))

            (text_w, text_h), _ = cv2.getTextSize(text, font, font_scale, text_thickness)
            text_x = center[0] - text_w // 2
            text_y = center[1] + text_h // 2

            # Shadow
            cv2.putText(
                result,
                text,
                (text_x + 1, text_y + 1),
                font,
                font_scale,
                (0, 0, 0),
                text_thickness + 1,
                cv2.LINE_AA,
            )
            # Text
            cv2.putText(
                result,
                text,
                (text_x, text_y),
                font,
                font_scale,
                self.style.text_color,
                text_thickness,
                cv2.LINE_AA,
            )

        return result


class MinimalProgressBar(ProgressIndicator):
    """Minimalist thin progress bar."""

    def __init__(self, total_tiles: int, position: str = "bottom"):
        style = ProgressStyle(
            height=6,
            margin=0,
            border_radius=0,
            show_percentage=False,
            show_tiles_count=False,
            show_shine=False,
            theme="minimal",
        )
        super().__init__(total_tiles, style, position)

    def render_on_frame(
        self, frame: np.ndarray, current_tile: int, current_time: float = 0.0
    ) -> np.ndarray:
        result = frame.copy()
        h, w = frame.shape[:2]

        bar_height = max(4, int(6 * min(w, h) / 1080))
        progress = current_tile / self.total_tiles
        filled_width = int(w * progress)

        # Position
        bar_y = h - bar_height if self.position == "bottom" else 0

        # Background
        cv2.rectangle(result, (0, bar_y), (w, bar_y + bar_height), (40, 40, 40), -1)

        # Progress (gradient)
        if filled_width > 0:
            gradient = self._create_gradient(filled_width, bar_height)
            result[bar_y : bar_y + bar_height, 0:filled_width] = gradient

        return result
