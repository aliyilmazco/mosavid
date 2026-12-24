"""
Media - H.264 encoding and audio muxing through the bundled ffmpeg binary
"""

from __future__ import annotations

import contextlib
import os
import subprocess
import tempfile
from collections.abc import Callable, Iterator
from fractions import Fraction

import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe

SAMPLE_RATE = 44100

# Without these tags players guess the color matrix of a video, and HD videos change their colors
BT709 = (
    *("-vf", "scale=out_color_matrix=bt709:out_range=tv", "-color_range", "tv"),
    *("-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"),
)


class MediaError(RuntimeError):
    """Raised when ffmpeg cannot read or write a media file."""


def _partial_path(path: str) -> str:
    """
    Temporary sibling of the target, so a failed run never leaves a broken file behind.

    It is absolute, because ffmpeg takes names such as "10:30.mp4" or "-x.mp4" for something else.
    """
    stem, extension = os.path.splitext(os.path.abspath(path))
    return f"{stem}.partial{extension}"


def _last_line(message: bytes) -> str:
    lines = message.decode("utf-8", "replace").strip().splitlines()
    return lines[-1] if lines else "unknown ffmpeg error"


def _run_ffmpeg(arguments: list[str], error: str) -> bytes:
    command = [get_ffmpeg_exe(), "-y", "-nostdin", "-loglevel", "error", *arguments]
    result = subprocess.run(command, capture_output=True, check=False)
    if result.returncode != 0:
        raise MediaError(f"{error}: {_last_line(result.stderr)}")
    return result.stdout


class VideoWriter:
    """Writes BGR frames to an H.264 file that phones, browsers and social apps can play."""

    def __init__(
        self,
        path: str,
        width: int,
        height: int,
        fps: float | Fraction,
        add_sound: Callable[[str, float], None] | None = None,
    ):
        """
        Args:
            path: Video file path. The file appears there once it is complete
            width: Video width
            height: Video height
            fps: Frames per second
            add_sound: Called with the path and duration of the encoded video before it is moved
                into place
        """
        if width < 2 or height < 2 or width % 2 or height % 2:
            raise ValueError(f"Video dimensions must be positive and even, got {width}x{height}")

        directory = os.path.dirname(path)
        if directory:
            os.makedirs(directory, exist_ok=True)

        self.path = path
        self.shape = (height, width, 3)
        self.fps = fps
        self.frame_count = 0
        self._add_sound = add_sound
        self._partial = _partial_path(path)
        self._log = tempfile.TemporaryFile()  # noqa: SIM115 - closed in release()
        self._process = subprocess.Popen(
            [
                *(get_ffmpeg_exe(), "-y", "-loglevel", "error"),
                *("-f", "rawvideo", "-pix_fmt", "bgr24"),
                *("-s", f"{width}x{height}", "-r", str(fps), "-i", "-"),
                *("-an", "-c:v", "libx264", "-preset", "fast", "-crf", "20", *BT709),
                *("-pix_fmt", "yuv420p", "-movflags", "+faststart", self._partial),
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=self._log,
        )

    def write(self, frame: np.ndarray) -> None:
        """Append one BGR frame."""
        if frame.shape != self.shape:
            raise ValueError(f"Frame shape {frame.shape} does not match video shape {self.shape}")
        try:
            self._process.stdin.write(np.ascontiguousarray(frame).data)
        except OSError:
            self.release()  # reports the reason ffmpeg gave
            raise
        self.frame_count += 1

    def release(self) -> None:
        """Finish encoding, add the sound and move the file into place."""
        with contextlib.suppress(OSError):
            self._process.stdin.close()
        code = self._process.wait()
        self._log.seek(0)
        message = self._log.read()
        self._log.close()
        try:
            if code != 0:
                raise MediaError(f"Failed to write video {self.path}: {_last_line(message)}")
            if self._add_sound:
                self._add_sound(self._partial, float(self.frame_count / self.fps))
            os.replace(self._partial, self.path)
        finally:
            self._discard()

    def _discard(self) -> None:
        if os.path.exists(self._partial):
            os.remove(self._partial)

    def __enter__(self) -> VideoWriter:
        return self

    def __exit__(self, exception_type, exception, traceback) -> None:
        if exception_type is None:
            self.release()
        elif self._process.poll() is None:
            self._process.kill()
            self._process.wait()
            self._log.close()
            self._discard()


def read_frames(path: str, width: int, height: int, fps: float | Fraction) -> Iterator[np.ndarray]:
    """
    Yield the BGR frames of a video at a constant frame rate.

    Phones record with a varying rate. Frames are repeated or left out where needed, so that every
    frame stays at its time and the sound still fits.
    """
    size = width * height * 3
    with tempfile.TemporaryFile() as log:
        process = subprocess.Popen(
            [
                *(get_ffmpeg_exe(), "-nostdin", "-loglevel", "error", "-i", os.path.abspath(path)),
                *("-map", "0:v:0", "-vf", f"fps={fps}:start_time=0,scale={width}:{height}"),
                *("-f", "rawvideo", "-pix_fmt", "bgr24", "-"),
            ],
            stdout=subprocess.PIPE,
            stderr=log,
        )
        try:
            while len(data := process.stdout.read(size)) == size:
                yield np.frombuffer(data, dtype=np.uint8).reshape(height, width, 3)
            if process.wait() != 0:
                log.seek(0)
                raise MediaError(f"Failed to read video {path}: {_last_line(log.read())}")
        finally:
            process.stdout.close()
            process.kill()
            process.wait()


def decode_audio(path: str, seconds: float | None = None) -> np.ndarray:
    """Decode an audio file, or its first seconds, to mono 16-bit samples."""
    limit = [] if seconds is None else ["-t", str(seconds)]
    raw = _run_ffmpeg(
        [
            *("-i", os.path.abspath(path), *limit, "-map", "0:a:0"),
            *("-f", "s16le", "-ac", "1", "-ar", str(SAMPLE_RATE), "-"),
        ],
        f"Could not read audio file {path}",
    )
    return np.frombuffer(raw, dtype=np.int16)


def add_audio(
    video_path: str,
    duration: float,
    music_path: str | None = None,
    volume: float = 0.5,
    fade_in: float = 2.0,
    fade_out: float = 2.0,
    effects_path: str | None = None,
) -> None:
    """Add looped background music and/or an effects track to a video, in place."""
    inputs = ["-i", video_path]
    filters = []
    labels = []

    if music_path:
        # Keep the fades short on short clips, otherwise they swallow the music.
        fade_in = min(fade_in, duration / 4)
        fade_out = min(fade_out, duration / 4)
        inputs += ["-stream_loop", "-1", "-i", os.path.abspath(music_path)]
        filters.append(
            f"[1:a]atrim=0:{duration:.3f},asetpts=PTS-STARTPTS,volume={volume},"
            f"afade=t=in:d={fade_in:.3f},"
            f"afade=t=out:st={duration - fade_out:.3f}:d={fade_out:.3f}[music]"
        )
        labels.append("[music]")
    if effects_path:
        inputs += ["-i", effects_path]
        filters.append(f"[{2 if music_path else 1}:a]anull[effects]")
        labels.append("[effects]")
    if not labels:
        return

    filters.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0[audio]")
    partial = _partial_path(video_path)
    try:
        _run_ffmpeg(
            [
                *inputs,
                *("-filter_complex", ";".join(filters), "-map", "0:v", "-map", "[audio]"),
                *("-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{duration:.3f}"),
                *("-movflags", "+faststart", partial),
            ],
            "Could not add audio",
        )
        os.replace(partial, video_path)
    finally:
        if os.path.exists(partial):
            os.remove(partial)


def copy_audio(source_path: str, video_path: str) -> None:
    """Copy the audio of one video, if it has any, onto another one, in place."""
    partial = _partial_path(video_path)
    try:
        _run_ffmpeg(
            [
                *(
                    "-i",
                    video_path,
                    "-i",
                    os.path.abspath(source_path),
                    "-map",
                    "0:v",
                    "-map",
                    "1:a?",
                ),
                *("-c:v", "copy", "-c:a", "aac", "-b:a", "192k"),
                *("-movflags", "+faststart", partial),
            ],
            "Could not copy the original audio",
        )
        os.replace(partial, video_path)
    finally:
        if os.path.exists(partial):
            os.remove(partial)
