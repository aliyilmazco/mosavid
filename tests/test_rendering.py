"""Tests that run the CLI end to end and read the resulting files back."""

import os
import shutil
import subprocess
import wave
from dataclasses import replace
from types import SimpleNamespace

import cv2
import numpy as np
import pytest
from click.testing import CliRunner
from imageio_ffmpeg import get_ffmpeg_exe

from mosavid.cli import PRESETS, cli, video_size_for
from mosavid.core.component_loader import ComponentLoader
from mosavid.media import MediaError, VideoWriter, decode_audio, read_frames

SAMPLE_RATE = 44100


@pytest.fixture
def run(tmp_path, sample_components_dir):
    def run_cli(command, *arguments, image=(160, 120)):
        source = tmp_path / "photo.png"
        rng = np.random.default_rng(3)
        cv2.imwrite(str(source), rng.integers(0, 255, (image[1], image[0], 3), dtype=np.uint8))
        output = tmp_path / "out.mp4"
        result = CliRunner().invoke(
            cli,
            [command, "-i", str(source), "-o", str(output), "-p", sample_components_dir]
            + [str(argument) for argument in arguments],
        )
        return result, output

    return run_cli


@pytest.fixture
def tone(tmp_path):
    """One second of a 440 Hz tone."""
    path = tmp_path / "tone.wav"
    samples = 12000 * np.sin(2 * np.pi * 440 * np.arange(SAMPLE_RATE) / SAMPLE_RATE)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(SAMPLE_RATE)
        handle.writeframes(samples.astype(np.int16).tobytes())
    return path


def probe(path):
    """(width, height, fps, frames) of a video file."""
    capture = cv2.VideoCapture(str(path))
    frames = 0
    while capture.read()[0]:
        frames += 1
    size = (cv2.CAP_PROP_FRAME_WIDTH, cv2.CAP_PROP_FRAME_HEIGHT)
    width, height = (int(capture.get(prop)) for prop in size)
    return width, height, capture.get(cv2.CAP_PROP_FPS), frames


def has_audio(path):
    try:
        return len(decode_audio(str(path))) > 0
    except MediaError:
        return False


class TestAudio:
    def test_music_is_looped_over_the_whole_video(self, run, tone):
        result, output = run("timelapse", "-d", 3, "-r", "360p", "--music", tone)
        assert result.exit_code == 0, result.output
        audio = decode_audio(str(output)).astype(float)
        assert len(audio) / SAMPLE_RATE == pytest.approx(3, abs=0.1)
        middle = audio[int(1.3 * SAMPLE_RATE) : int(1.7 * SAMPLE_RATE)]
        assert np.sqrt(np.mean(middle**2)) > 1000

    def test_no_music_means_no_audio_track(self, run):
        result, output = run("timelapse", "-d", 1, "-r", "360p")
        assert result.exit_code == 0, result.output
        assert not has_audio(output)

    def test_sound_effects_are_audible(self, run):
        result, output = run("satisfying", "-s", 20, "-t", 20, "--sound-effects")
        assert result.exit_code == 0, result.output
        assert np.abs(decode_audio(str(output))).max() > 2000

    def test_music_and_sound_effects_together(self, run, tone):
        result, output = run("satisfying", "-s", 20, "-t", 20, "--sound-effects", "-m", tone)
        assert result.exit_code == 0, result.output
        assert has_audio(output)

    def test_missing_music_file_is_an_error(self, run):
        result, output = run("timelapse", "-d", 1, "--music", "nope.mp3")
        assert result.exit_code != 0
        assert "nope.mp3" in result.output
        assert not output.exists()

    def test_unreadable_music_file_is_an_error(self, run, tmp_path):
        broken = tmp_path / "broken.mp3"
        broken.write_text("this is not music")
        output = tmp_path / "out.mp4"
        output.write_text("an earlier result")
        result, _ = run("timelapse", "-d", 1, "-r", "360p", "--music", broken)
        assert result.exit_code != 0
        assert "Could not read audio file" in result.output
        assert "Video saved" not in result.output
        assert output.read_text() == "an earlier result"
        assert not list(tmp_path.glob("*.partial*"))

    def test_empty_music_file_is_an_error(self, run, tmp_path):
        """Looping it would never end."""
        path = tmp_path / "empty.wav"
        with wave.open(str(path), "wb") as handle:
            handle.setnchannels(1)
            handle.setsampwidth(2)
            handle.setframerate(SAMPLE_RATE)
        result, output = run("timelapse", "-d", 1, "-r", "360p", "--music", path)
        assert result.exit_code == 1
        assert "No sound in music file" in result.output
        assert not output.exists()

    @pytest.mark.parametrize("enabled", [True, False])
    def test_preset_decides_about_sound_effects(self, run, monkeypatch, enabled):
        preset = replace(PRESETS["quick_demo"], include_sound_effects=enabled)
        monkeypatch.setitem(PRESETS, "quick_demo", preset)
        result, output = run("preset", "-P", "quick_demo")
        assert result.exit_code == 0, result.output
        assert has_audio(output) == enabled


class TestResolution:
    @pytest.mark.parametrize("command", ["timelapse", "satisfying", "comparison"])
    @pytest.mark.parametrize("stride", [10, 15])
    def test_auto_follows_the_mosaic(self, run, command, stride):
        short = {
            "timelapse": ["-d", 1],
            "satisfying": ["-t", 200],
            "comparison": ["--hold-time", 0.1, "--transition-time", 0.1],
        }[command]
        result, output = run(command, "-r", "auto", "-s", stride, *short, image=(165, 135))
        assert result.exit_code == 0, result.output
        tiles = (165 // stride * stride, 135 // stride * stride)
        assert probe(output)[:2] == (tiles[0] // 2 * 2, tiles[1] // 2 * 2)

    def test_side_by_side_auto(self, run):
        result, output = run(
            "comparison", "--style", "side_by_side", "-r", "auto", "--hold-time", 0.2
        )
        assert result.exit_code == 0, result.output
        assert probe(output)[:2] == (320, 120)

    @pytest.mark.parametrize("fit", ["pad", "crop", "extend"])
    def test_portrait_video_from_landscape_image(self, run, fit):
        result, output = run("timelapse", "-d", 1, "-r", "shorts", "--fit", fit)
        assert result.exit_code == 0, result.output
        assert probe(output)[:2] == (1080, 1920)

    @pytest.mark.parametrize("size", [(4030, 3020), (3000, 4000), (8000, 100), (8000, 8000)])
    def test_auto_is_never_larger_than_4k(self, size):
        width, height = video_size_for("auto", SimpleNamespace(output_dimensions=size))
        assert max(width, height) <= 3840
        assert width * height <= 3840 * 2160
        assert width / height == pytest.approx(size[0] / size[1], rel=0.06)

    def test_auto_keeps_smaller_sizes(self):
        engine = SimpleNamespace(output_dimensions=(1365, 1020))
        assert video_size_for("auto", engine) == (1364, 1020)

    def test_preset(self, run):
        result, output = run("preset", "-P", "quick_demo", image=(320, 180))
        assert result.exit_code == 0, result.output
        width, height, fps, frames = probe(output)
        assert (width, height) == (1280, 720)
        assert 5 <= frames / fps <= 30


class TestVideoInput:
    @pytest.fixture
    def clip(self, tmp_path):
        """One second at 30000/1001 frames per second, with sound."""
        path = tmp_path / "clip.mp4"
        subprocess.run(
            [
                *(get_ffmpeg_exe(), "-y", "-loglevel", "error"),
                *("-f", "lavfi", "-i", "testsrc2=size=140x124:rate=30000/1001:duration=1"),
                *("-f", "lavfi", "-i", "sine=duration=1", "-pix_fmt", "yuv420p", str(path)),
            ],
            check=True,
        )
        return path

    def test_keeps_frame_rate_and_sound(self, clip, tmp_path, sample_components_dir):
        output = tmp_path / "mosaic.mp4"
        result = CliRunner().invoke(
            cli,
            ["video", "-i", str(clip), "-o", str(output), "-p", sample_components_dir]
            + ["-s", "15", "--overlay-ratio", "0.2"],
        )
        assert result.exit_code == 0, result.output
        width, height, fps, frames = probe(output)
        assert (width, height) == (134, 120)  # 9x8 tiles, made even
        assert fps == pytest.approx(30000 / 1001, abs=0.001)
        assert frames == probe(clip)[3]
        assert has_audio(output)

    def test_varying_frame_rate_stays_in_sync(self, tmp_path, sample_components_dir):
        """30 frames per second, then 10, like a phone in the dark. It turns white at 1.5 s."""
        clip = tmp_path / "phone.mp4"
        picture = (
            "color=black:size=80x80:rate=30:duration=3,"
            "drawbox=color=white:t=fill:enable='gte(t,1.5)',select='lt(t,1)+not(mod(n,3))'"
        )
        subprocess.run(
            [
                *(get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "lavfi", "-i", picture),
                *("-fps_mode", "vfr", "-pix_fmt", "yuv420p", str(clip)),
            ],
            check=True,
        )
        output = tmp_path / "mosaic.mp4"
        result = CliRunner().invoke(
            cli, ["video", "-i", str(clip), "-o", str(output), "-p", sample_components_dir]
        )
        assert result.exit_code == 0, result.output
        _, _, fps, frames = probe(output)
        assert frames / fps == pytest.approx(3, abs=0.15)
        brightness = [frame.mean() for frame in read_frames(str(output), 80, 80, 30)]
        change = int(np.argmax(np.abs(np.diff(brightness)))) + 1
        assert change / 30 == pytest.approx(1.5, abs=0.1)

    def test_rotated_recording(self, clip, tmp_path, sample_components_dir):
        rotated = tmp_path / "rotated.mp4"
        subprocess.run(
            [
                *(get_ffmpeg_exe(), "-y", "-loglevel", "error", "-display_rotation", "90"),
                *("-i", str(clip), "-c", "copy", str(rotated)),
            ],
            check=True,
        )
        output = tmp_path / "mosaic.mp4"
        result = CliRunner().invoke(
            cli, ["video", "-i", str(rotated), "-o", str(output), "-p", sample_components_dir]
        )
        assert result.exit_code == 0, result.output
        assert probe(output)[:2] == (120, 140)

    def test_input_is_never_overwritten(self, clip):
        before = clip.read_bytes()
        result = CliRunner().invoke(cli, ["video", "-i", str(clip), "-o", str(clip)])
        assert result.exit_code != 0
        assert clip.read_bytes() == before

    def test_not_a_video(self, tmp_path):
        path = tmp_path / "text.mp4"
        path.write_text("not a video")
        result = CliRunner().invoke(cli, ["video", "-i", str(path), "-o", str(tmp_path / "o.mp4")])
        assert result.exit_code == 1
        assert "Failed to read video" in result.output

    def test_fast_path_matches_the_engine(self, sample_engine):
        frame = sample_engine.input_image
        np.testing.assert_array_equal(
            sample_engine.mosaic_from_frame(frame), sample_engine.generate_mosaic()
        )


class TestVideoWriter:
    def test_hd_colors_survive(self, tmp_path):
        """Players read HD video with the BT.709 matrix."""
        path = tmp_path / "green.mp4"
        color = (0, 180, 0)
        with VideoWriter(str(path), 1280, 720, 30) as writer:
            for _ in range(3):
                writer.write(np.full((720, 1280, 3), color, dtype=np.uint8))
        raw = subprocess.run(
            [
                *(get_ffmpeg_exe(), "-loglevel", "error", "-i", str(path), "-frames:v", "1"),
                *("-vf", "scale=in_color_matrix=bt709", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"),
            ],
            capture_output=True,
            check=True,
        ).stdout
        pixel = np.frombuffer(raw, np.uint8).reshape(720, 1280, 3)[300, 300]
        np.testing.assert_allclose(pixel.astype(int), color, atol=4)

    def test_failed_sound_keeps_the_earlier_file(self, tmp_path):
        path = tmp_path / "x.mp4"
        path.write_text("an earlier result")

        def fail(video_path, duration):
            raise MediaError("no sound")

        with (
            pytest.raises(MediaError, match="no sound"),
            VideoWriter(str(path), 100, 100, 30, fail) as writer,
        ):
            writer.write(np.zeros((100, 100, 3), dtype=np.uint8))
        assert [entry.name for entry in tmp_path.iterdir()] == ["x.mp4"]
        assert path.read_text() == "an earlier result"

    def test_rejects_odd_and_empty_sizes(self, tmp_path):
        for size in [(0, 0), (101, 100), (100, 101)]:
            with pytest.raises(ValueError, match="even"):
                VideoWriter(str(tmp_path / "x.mp4"), *size, 30)

    def test_failed_run_leaves_nothing_behind(self, tmp_path):
        with (
            pytest.raises(RuntimeError, match="boom"),
            VideoWriter(str(tmp_path / "x.mp4"), 100, 100, 30) as writer,
        ):
            writer.write(np.zeros((100, 100, 3), dtype=np.uint8))
            raise RuntimeError("boom")
        assert not list(tmp_path.iterdir())

    def test_unknown_format_is_reported(self, tmp_path):
        with (
            pytest.raises((MediaError, OSError)),
            VideoWriter(str(tmp_path / "x.unknown"), 100, 100, 30) as writer,
        ):
            for _ in range(200):
                writer.write(np.zeros((100, 100, 3), dtype=np.uint8))
        assert not list(tmp_path.iterdir())


class TestPaths:
    """Windows user folders often contain such letters."""

    @pytest.fixture
    def folder(self, tmp_path, sample_components_dir):
        folder = tmp_path / "Şükrü Ağaoğlu 日本"
        shutil.copytree(sample_components_dir, folder / "tiles")
        image = np.random.default_rng(3).integers(0, 255, (120, 160, 3), dtype=np.uint8)
        cv2.imencode(".png", image)[1].tofile(folder / "fotoğraf.png")
        return folder

    def test_letters_outside_ascii(self, folder, tone):
        music = folder / "müzik.wav"
        shutil.copy(tone, music)
        shared = ["-p", str(folder / "tiles"), "-s", "40"]
        for arguments in (
            ["image", "-i", folder / "fotoğraf.png", "-o", folder / "çıktı.png"],
            [
                *("timelapse", "-i", folder / "fotoğraf.png", "-o", folder / "çıktı.mp4"),
                *("-m", music, "-d", 1),
            ],
            ["video", "-i", folder / "çıktı.mp4", "-o", folder / "ığ.mp4"],
        ):
            result = CliRunner().invoke(cli, [str(argument) for argument in arguments] + shared)
            assert result.exit_code == 0, result.output
        assert (folder / "çıktı.png").stat().st_size > 0
        assert has_audio(folder / "ığ.mp4")

    @pytest.mark.skipif(os.name == "nt", reason="not allowed in Windows file names")
    def test_names_that_ffmpeg_would_misread(self, folder, monkeypatch):
        monkeypatch.chdir(folder)
        for name in ("10:30.mp4", "-x.mp4"):
            result = CliRunner().invoke(
                cli,
                ["timelapse", "-i", "fotoğraf.png", f"--output={name}", "-d", "1", "-s", "40"],
            )
            assert result.exit_code == 0, result.output
            assert (folder / name).exists()


class TestErrors:
    def test_empty_pool_is_a_short_message(self, run, tmp_path):
        empty = tmp_path / "empty"
        empty.mkdir()
        result, _ = run("timelapse", "-p", empty)
        assert result.exit_code == 1
        assert result.output.strip().splitlines()[-1].startswith("Error: No images found")

    def test_unknown_image_format(self, run, tmp_path):
        result, _ = run("image", "-o", tmp_path / "mosaic.xyz")
        assert result.exit_code == 2
        assert "Unknown file type" in result.output

    @pytest.mark.parametrize("name", ["video.webm", "video", "video.gif"])
    def test_unknown_video_format(self, run, tmp_path, name):
        result, _ = run("timelapse", "-o", tmp_path / name)
        assert result.exit_code == 2
        assert "Unknown file type" in result.output

    @pytest.mark.parametrize("command", ["image", "timelapse", "satisfying", "preset", "video"])
    def test_input_is_never_replaced(self, tmp_path, command):
        photo = tmp_path / ("photo.png" if command == "image" else "photo.mp4")
        photo.write_text("precious")
        for arguments in (
            ["-i", str(photo), "-o", str(photo)],
            ["-o", str(photo), "-i", str(photo)],
        ):
            result = CliRunner().invoke(cli, [command, *arguments])
            assert result.exit_code == 2
            assert "same file" in result.output
            assert photo.read_text() == "precious"

    def test_quiet_prints_nothing(self, tmp_path, sample_components_dir):
        photo = tmp_path / "photo.png"
        cv2.imwrite(str(photo), np.zeros((80, 80, 3), dtype=np.uint8))
        for command, name in (("image", "o.png"), ("timelapse", "o.mp4"), ("quick-test", "q.mp4")):
            arguments = ["-i", str(photo), "-o", str(tmp_path / name), "-p", sample_components_dir]
            result = CliRunner().invoke(cli, ["--quiet", command, *arguments])
            assert result.exit_code == 0, result.output
            assert result.output == ""
            assert (tmp_path / name).exists()


def test_tiles_are_cropped_and_not_squeezed(tmp_path):
    """Only the center square of a wide image becomes the tile."""
    image = np.zeros((100, 300, 3), dtype=np.uint8)
    image[:, 100:200] = 255
    cv2.imwrite(str(tmp_path / "wide.png"), image)
    tiles, colors = ComponentLoader(str(tmp_path), 20).load_components()
    assert tiles[0].min() == 255
    assert colors[0].tolist() == [255, 255, 255]
