"""Tests for the frames and durations that the video generators produce."""

import numpy as np
import pytest

from mosavid.audio.audio_manager import AudioManager
from mosavid.audio.sound_effects import SoundEffectManager
from mosavid.config.presets import PRESETS
from mosavid.core.component_loader import ComponentLoader
from mosavid.core.mosaic_engine import MosaicEngine
from mosavid.core.tile_matcher import TileMatcher
from mosavid.effects.animations import AnimationType
from mosavid.effects.text_overlay import TextOverlay
from mosavid.generators import base_generator
from mosavid.generators.base_generator import VideoConfig
from mosavid.generators.comparison_generator import ComparisonVideoGenerator, SideBySideGenerator
from mosavid.generators.satisfying_generator import (
    FastSatisfyingGenerator,
    SatisfyingVideoGenerator,
)
from mosavid.generators.speed_curve import SpeedCurve
from mosavid.generators.timelapse_generator import (
    AdaptiveTimelapseGenerator,
    TimelapseVideoGenerator,
)


class RecordingWriter:
    """Stands in for VideoWriter: keeps the frames that matter, writes no file."""

    last = None
    keep_frames = False

    def __init__(self, path, width, height, fps, add_sound=None):
        self.shape = (height, width, 3)
        self.frame_count = 0
        self.first_frame = None
        self.last_frame = None
        self.frames = []
        RecordingWriter.last = self

    def write(self, frame):
        assert frame.shape == self.shape
        if self.first_frame is None:
            self.first_frame = frame.copy()
        self.last_frame = frame
        if self.keep_frames:
            self.frames.append(frame.copy())
        self.frame_count += 1

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return None


@pytest.fixture(autouse=True)
def recorder(monkeypatch):
    monkeypatch.setattr(base_generator, "VideoWriter", RecordingWriter)
    return RecordingWriter


@pytest.fixture
def make_engine(sample_components_dir):
    def make(width, height, stride):
        rng = np.random.default_rng(7)
        image = rng.integers(0, 255, (height, width, 3), dtype=np.uint8)
        loader = ComponentLoader(sample_components_dir, tile_size=stride)
        loader.load_components()
        return MosaicEngine(image, loader, TileMatcher(loader.avg_colors), stride)

    return make


class TestSatisfyingVideo:
    @pytest.mark.parametrize("order", ["row_by_row", "random", "spiral", "center_out"])
    @pytest.mark.parametrize("animation", list(AnimationType))
    def test_animation_leaves_no_trace(self, make_engine, recorder, animation, order):
        """The finished video has to show exactly the static mosaic."""
        engine = make_engine(100, 80, 10)
        SatisfyingVideoGenerator(
            engine,
            VideoConfig(100, 80, 30),
            tiles_per_second=40,
            animation_type=animation,
            placement_order=order,
        ).generate()
        np.testing.assert_array_equal(recorder.last.last_frame, engine.generate_mosaic())

    @pytest.mark.parametrize("easing", [True, False])
    @pytest.mark.parametrize("speed", [2, 5, 10, 60, 500])
    def test_speed_is_respected(self, make_engine, recorder, speed, easing):
        """Speeds above 5 tiles per second used to be capped by the animation length."""
        engine = make_engine(100, 100, 10)
        SatisfyingVideoGenerator(
            engine, VideoConfig(100, 100, 30), tiles_per_second=speed, speed_easing=easing
        ).generate()
        expected = 100 / speed + SatisfyingVideoGenerator.extra_seconds()
        assert recorder.last.frame_count / 30 == pytest.approx(expected, abs=0.35)

    def test_intro_and_outro_show_the_original(self, make_engine, recorder):
        engine = make_engine(100, 100, 10)
        SatisfyingVideoGenerator(
            engine, VideoConfig(100, 100, 30), tiles_per_second=100, intro=True, outro=True
        ).generate()
        np.testing.assert_array_equal(recorder.last.first_frame, engine.input_image)
        np.testing.assert_array_equal(recorder.last.last_frame, engine.input_image)

    def test_title_does_not_stay_on_the_mosaic(self, make_engine, recorder):
        engine = make_engine(100, 100, 10)
        generator = SatisfyingVideoGenerator(engine, VideoConfig(100, 100, 30), tiles_per_second=50)
        overlay = TextOverlay()
        overlay.add_title("Title", duration=1.0)
        generator.set_text_overlay(overlay)
        generator.generate()
        np.testing.assert_array_equal(recorder.last.last_frame, engine.generate_mosaic())

    def test_sounds_play_when_the_tiles_land(self, make_engine, recorder, monkeypatch):
        monkeypatch.setattr(recorder, "keep_frames", True)
        engine = make_engine(100, 100, 10)
        generator = SatisfyingVideoGenerator(
            engine,
            VideoConfig(100, 100, 30, audio_enabled=False),
            tiles_per_second=5,
            sound_effects=SoundEffectManager(),
        )
        audio = AudioManager()
        generator.set_audio_manager(audio)
        generator.generate()
        times = [time for time, _, _ in audio.get_sound_events()]
        assert len(times) == 100
        mosaic = engine.generate_mosaic()
        for time, row, column in ((times[0], 0, 0), (times[9], 0, 9), (times[-1], 9, 9)):
            tile = np.s_[row * 10 : row * 10 + 10, column * 10 : column * 10 + 10]
            finished = [np.array_equal(frame[tile], mosaic[tile]) for frame in recorder.last.frames]
            assert round(time * 30) == finished.index(True)

    def test_quick_test_length(self, make_engine, recorder):
        FastSatisfyingGenerator(
            make_engine(300, 200, 5), VideoConfig(300, 200, 15), duration_seconds=8
        ).generate()
        assert recorder.last.frame_count / 15 == pytest.approx(8, abs=0.2)


class TestPresetDurations:
    @pytest.mark.parametrize("size", [(20, 20), (100, 80), (400, 300)])
    @pytest.mark.parametrize("name", list(PRESETS))
    def test_video_stays_inside_the_promised_duration(self, make_engine, recorder, name, size):
        preset = PRESETS[name]
        engine = make_engine(*size, 4)
        extra = SatisfyingVideoGenerator.extra_seconds(preset.include_intro, preset.include_outro)
        SatisfyingVideoGenerator(
            engine,
            VideoConfig(40, 40, preset.fps),
            tiles_per_second=preset.speed_for(engine.total_tiles, extra),
            animation_type=AnimationType(preset.animation),
            intro=preset.include_intro,
            outro=preset.include_outro,
        ).generate()
        seconds = recorder.last.frame_count / preset.fps
        assert preset.min_duration <= seconds <= preset.max_duration

    def test_own_speed_is_kept_when_it_fits(self):
        assert PRESETS["short"].speed_for(300) == PRESETS["short"].tiles_per_second


class TestTimelapse:
    @pytest.mark.parametrize("size", [(30, 20), (100, 100), (400, 300)])
    @pytest.mark.parametrize("duration", [1, 2, 10])
    def test_duration_is_exact(self, make_engine, recorder, duration, size):
        engine = make_engine(*size, 5)
        TimelapseVideoGenerator(
            engine, VideoConfig(*size, 30), duration_seconds=duration
        ).generate()
        assert recorder.last.frame_count == duration * 30
        np.testing.assert_array_equal(recorder.last.last_frame, engine.generate_mosaic())

    @pytest.mark.parametrize("easing", [True, False])
    def test_adaptive_duration_is_exact(self, make_engine, recorder, easing):
        engine = make_engine(100, 100, 5)
        AdaptiveTimelapseGenerator(
            engine, VideoConfig(100, 100, 30), duration_seconds=4, speed_easing=easing
        ).generate()
        assert recorder.last.frame_count == 4 * 30
        np.testing.assert_array_equal(recorder.last.last_frame, engine.generate_mosaic())

    def test_adaptive_without_easing_speeds_up(self, make_engine):
        generator = AdaptiveTimelapseGenerator(make_engine(100, 100, 5), speed_easing=False)
        steps = np.diff(generator._tiles_after_frame(20))
        assert steps[-1] > steps[0]


class TestComparison:
    @pytest.mark.parametrize("style", ["wipe", "fade", "slide", "slider"])
    def test_shows_original_and_mosaic_in_place(self, make_engine, recorder, monkeypatch, style):
        """Edge pixels that fill no tile are dropped from both images."""
        monkeypatch.setattr(recorder, "keep_frames", True)
        engine = make_engine(105, 103, 10)
        ComparisonVideoGenerator(
            engine,
            VideoConfig(100, 100, 10),
            comparison_style=style,
            hold_duration=0.5,
            transition_duration=0.5,
        ).generate()
        original = engine.input_image[:100, :100]
        mosaic = engine.generate_mosaic()
        # The slider only shows both at once: look at the outer columns, away from its handle
        parts = [np.s_[:, :5], np.s_[:, -5:]] if style == "slider" else [np.s_[:]]
        for image in (original, mosaic):
            assert any(
                np.array_equal(frame[part], image[part])
                for frame in recorder.last.frames
                for part in parts
            )

    def test_side_by_side(self, make_engine, recorder):
        SideBySideGenerator(make_engine(100, 100, 10), VideoConfig(320, 180, 10), 1).generate()
        assert recorder.last.frame_count == 10


class TestSpeedCurve:
    @pytest.mark.parametrize("enabled", [True, False])
    def test_start_frames(self, enabled):
        starts = SpeedCurve(enabled=enabled).start_frames(1000, 0.5)
        assert starts[0] == 0
        assert np.all(np.diff(starts) > 0)
        assert starts[-1] < 500

    def test_no_tiles(self):
        assert len(SpeedCurve().start_frames(0, 1)) == 0
