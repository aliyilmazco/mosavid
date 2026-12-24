"""
Transitions - Visual transition effects
"""

from enum import Enum

import cv2
import numpy as np


class TransitionType(Enum):
    """Transition types."""

    FADE = "fade"
    WIPE_LEFT = "wipe_left"
    WIPE_RIGHT = "wipe_right"
    WIPE_UP = "wipe_up"
    WIPE_DOWN = "wipe_down"
    SLIDE = "slide"
    ZOOM = "zoom"
    DISSOLVE = "dissolve"


class TransitionEffect:
    """Visual transition effects."""

    def __init__(
        self, transition_type: TransitionType = TransitionType.FADE, duration_frames: int = 30
    ):
        """
        Args:
            transition_type: Transition type
            duration_frames: Transition duration (frames)
        """
        self.transition_type = transition_type
        self.duration_frames = duration_frames

    def apply(self, frame_from: np.ndarray, frame_to: np.ndarray, progress: float) -> np.ndarray:
        """
        Apply transition between two frames.

        Args:
            frame_from: Source frame
            frame_to: Destination frame
            progress: Transition progress (0.0 - 1.0)

        Returns:
            Transitioned frame
        """
        progress = max(0.0, min(1.0, progress))

        if self.transition_type == TransitionType.FADE:
            return self._fade(frame_from, frame_to, progress)

        elif self.transition_type == TransitionType.WIPE_LEFT:
            return self._wipe(frame_from, frame_to, progress, "left")

        elif self.transition_type == TransitionType.WIPE_RIGHT:
            return self._wipe(frame_from, frame_to, progress, "right")

        elif self.transition_type == TransitionType.WIPE_UP:
            return self._wipe(frame_from, frame_to, progress, "up")

        elif self.transition_type == TransitionType.WIPE_DOWN:
            return self._wipe(frame_from, frame_to, progress, "down")

        elif self.transition_type == TransitionType.SLIDE:
            return self._slide(frame_from, frame_to, progress)

        elif self.transition_type == TransitionType.ZOOM:
            return self._zoom(frame_from, frame_to, progress)

        elif self.transition_type == TransitionType.DISSOLVE:
            return self._dissolve(frame_from, frame_to, progress)

        return frame_to

    def _fade(self, frame_from: np.ndarray, frame_to: np.ndarray, progress: float) -> np.ndarray:
        """Fade transition."""
        return cv2.addWeighted(frame_from, 1 - progress, frame_to, progress, 0)

    def _wipe(
        self, frame_from: np.ndarray, frame_to: np.ndarray, progress: float, direction: str
    ) -> np.ndarray:
        """Wipe transition."""
        h, w = frame_from.shape[:2]
        result = frame_from.copy()

        if direction == "left":
            boundary = int(w * progress)
            result[:, :boundary] = frame_to[:, :boundary]

        elif direction == "right":
            boundary = int(w * (1 - progress))
            result[:, boundary:] = frame_to[:, boundary:]

        elif direction == "up":
            boundary = int(h * progress)
            result[:boundary, :] = frame_to[:boundary, :]

        elif direction == "down":
            boundary = int(h * (1 - progress))
            result[boundary:, :] = frame_to[boundary:, :]

        return result

    def _slide(self, frame_from: np.ndarray, frame_to: np.ndarray, progress: float) -> np.ndarray:
        """Slide transition (right to left)."""
        h, w = frame_from.shape[:2]
        offset = int(w * progress)

        result = np.zeros_like(frame_from)

        # Old frame slides out
        if w - offset > 0:
            result[:, : w - offset] = frame_from[:, offset:]

        # New frame enters
        if offset > 0:
            result[:, w - offset :] = frame_to[:, :offset]

        return result

    def _zoom(self, frame_from: np.ndarray, frame_to: np.ndarray, progress: float) -> np.ndarray:
        """Zoom transition."""
        h, w = frame_from.shape[:2]

        # Old frame shrinks
        scale_from = 1 - progress * 0.5
        new_h_from = int(h * scale_from)
        new_w_from = int(w * scale_from)

        if new_w_from > 0 and new_h_from > 0:
            resized = cv2.resize(frame_from, (new_w_from, new_h_from))
            frame_from = cv2.resize(resized, (w, h))
        else:
            pass

        # New frame grows
        scale_to = progress
        if scale_to > 0:
            return cv2.addWeighted(frame_from, 1 - progress, frame_to, progress, 0)

        return frame_from

    def _dissolve(
        self, frame_from: np.ndarray, frame_to: np.ndarray, progress: float
    ) -> np.ndarray:
        """Dissolve transition (random pixel replacement)."""
        h, w = frame_from.shape[:2]

        # Create random mask
        np.random.seed(42)  # For consistency
        mask = np.random.random((h, w)) < progress

        result = frame_from.copy()
        result[mask] = frame_to[mask]

        return result


def create_split_view(
    original: np.ndarray,
    mosaic: np.ndarray,
    split_position: float = 0.5,
    orientation: str = "vertical",
    show_line: bool = True,
) -> np.ndarray:
    """
    Create side-by-side comparison view.

    Args:
        original: Original image
        mosaic: Mosaic image
        split_position: Split position (0.0 - 1.0)
        orientation: 'vertical' or 'horizontal'
        show_line: Show separator line

    Returns:
        Combined image
    """
    h, w = original.shape[:2]
    result = np.zeros_like(original)

    if orientation == "vertical":
        boundary = int(w * split_position)
        result[:, :boundary] = original[:, :boundary]
        result[:, boundary:] = mosaic[:, boundary:]

        if show_line:
            cv2.line(result, (boundary, 0), (boundary, h), (255, 255, 255), 2)

    else:  # horizontal
        boundary = int(h * split_position)
        result[:boundary, :] = original[:boundary, :]
        result[boundary:, :] = mosaic[boundary:, :]

        if show_line:
            cv2.line(result, (0, boundary), (w, boundary), (255, 255, 255), 2)

    return result
