"""
Tests for the CLI using Click's CliRunner.

These tests exercise the CLI surface without creating actual videos.
"""

import pytest
from click.testing import CliRunner

from mosavid import __version__
from mosavid.cli import cli


@pytest.fixture
def runner():
    return CliRunner()


# ---------------------------------------------------------------------------
# --help
# ---------------------------------------------------------------------------


class TestCLIHelp:
    def test_main_help(self, runner):
        result = runner.invoke(cli, ["--help"])
        assert result.exit_code == 0
        assert "Photomosaic Video Generator" in result.output

    def test_satisfying_help(self, runner):
        result = runner.invoke(cli, ["satisfying", "--help"])
        assert result.exit_code == 0
        assert "--input" in result.output

    def test_timelapse_help(self, runner):
        result = runner.invoke(cli, ["timelapse", "--help"])
        assert result.exit_code == 0
        assert "--input" in result.output

    def test_comparison_help(self, runner):
        result = runner.invoke(cli, ["comparison", "--help"])
        assert result.exit_code == 0
        assert "--input" in result.output

    def test_preset_help(self, runner):
        result = runner.invoke(cli, ["preset", "--help"])
        assert result.exit_code == 0
        assert "--preset" in result.output

    def test_quick_test_help(self, runner):
        result = runner.invoke(cli, ["quick-test", "--help"])
        assert result.exit_code == 0


# ---------------------------------------------------------------------------
# list-options
# ---------------------------------------------------------------------------


class TestListOptions:
    def test_returns_zero(self, runner):
        result = runner.invoke(cli, ["list-options"])
        assert result.exit_code == 0

    def test_output_contains_presets(self, runner):
        result = runner.invoke(cli, ["list-options"])
        assert "short" in result.output
        assert "standard" in result.output

    def test_output_contains_animations(self, runner):
        result = runner.invoke(cli, ["list-options"])
        assert "drop_in" in result.output
        assert "fade_in" in result.output

    def test_output_contains_placement_orders(self, runner):
        result = runner.invoke(cli, ["list-options"])
        assert "row_by_row" in result.output
        assert "spiral" in result.output

    def test_output_contains_resolutions(self, runner):
        result = runner.invoke(cli, ["list-options"])
        assert "1080p" in result.output
        assert "4k" in result.output


# ---------------------------------------------------------------------------
# Missing required options
# ---------------------------------------------------------------------------


class TestMissingInput:
    def test_satisfying_missing_input(self, runner):
        """Running satisfying without --input should fail."""
        result = runner.invoke(cli, ["satisfying"])
        assert result.exit_code != 0
        assert (
            "Missing" in result.output
            or "required" in result.output.lower()
            or "Error" in result.output
        )

    def test_timelapse_missing_input(self, runner):
        result = runner.invoke(cli, ["timelapse"])
        assert result.exit_code != 0

    def test_comparison_missing_input(self, runner):
        result = runner.invoke(cli, ["comparison"])
        assert result.exit_code != 0

    def test_preset_missing_input(self, runner):
        result = runner.invoke(cli, ["preset"])
        assert result.exit_code != 0

    def test_quick_test_missing_input(self, runner):
        result = runner.invoke(cli, ["quick-test"])
        assert result.exit_code != 0


# ---------------------------------------------------------------------------
# Version
# ---------------------------------------------------------------------------


class TestVersion:
    def test_version(self, runner):
        result = runner.invoke(cli, ["--version"])
        assert result.exit_code == 0
        assert __version__ in result.output


# ---------------------------------------------------------------------------
# New image command
# ---------------------------------------------------------------------------


class TestImageCommand:
    def test_image_help(self, runner):
        result = runner.invoke(cli, ["image", "--help"])
        assert result.exit_code == 0
        assert "--input" in result.output
        assert "--output" in result.output

    def test_image_missing_input(self, runner):
        result = runner.invoke(cli, ["image"])
        assert result.exit_code != 0


# ---------------------------------------------------------------------------
# Verbose / quiet flags
# ---------------------------------------------------------------------------


class TestVerboseQuiet:
    def test_verbose_flag_exists(self, runner):
        result = runner.invoke(cli, ["--help"])
        assert "--verbose" in result.output or "-v" in result.output

    def test_quiet_flag_exists(self, runner):
        result = runner.invoke(cli, ["--help"])
        assert "--quiet" in result.output or "-q" in result.output
