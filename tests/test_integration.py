"""Integration tests that verify actual file generation."""

import os

import cv2
import numpy as np
import pytest
from click.testing import CliRunner

from cli import cli


@pytest.fixture
def runner():
    return CliRunner()


@pytest.fixture
def small_input_image(tmp_path):
    """Create a small 30x30 test image."""
    img = np.random.randint(0, 255, (30, 30, 3), dtype=np.uint8)
    path = str(tmp_path / "input.jpg")
    cv2.imwrite(path, img)
    return path


class TestImageGeneration:
    def test_image_command_creates_file(self, runner, small_input_image, tmp_path):
        """image command should create an actual PNG file."""
        output = str(tmp_path / "mosaic.png")
        result = runner.invoke(
            cli,
            ["image", "-i", small_input_image, "-o", output, "--pool", "face", "--stride", "10"],
        )
        assert result.exit_code == 0, result.output
        assert os.path.exists(output)
        img = cv2.imread(output)
        assert img is not None
        assert img.shape[2] == 3  # BGR

    def test_image_output_dimensions(self, runner, small_input_image, tmp_path):
        """Output mosaic dimensions should match tiles * stride."""
        output = str(tmp_path / "mosaic.png")
        result = runner.invoke(
            cli,
            ["image", "-i", small_input_image, "-o", output, "--pool", "face", "--stride", "10"],
        )
        assert result.exit_code == 0
        img = cv2.imread(output)
        # 30x30 with stride 10 = 3x3 grid = 30x30 output
        assert img.shape[0] == 30
        assert img.shape[1] == 30


class TestMosaicEndToEnd:
    def test_engine_produces_non_black_output(self, sample_engine):
        """Full mosaic generation should produce a non-black image."""
        mosaic = sample_engine.generate_mosaic()
        assert np.any(mosaic > 0)
        assert mosaic.dtype == np.uint8
