"""The README may only promise what the program can do."""

import re
import shlex
from pathlib import Path

import pytest

from mosavid.cli import cli
from mosavid.config.presets import PRESETS
from mosavid.config.settings import ANIMATION_TYPES, PLACEMENT_ORDERS, RESOLUTIONS

README = (Path(__file__).parent.parent / "README.md").read_text(encoding="utf-8")
README = README.replace("\\\n", " ")  # Commands on several lines
COMMANDS = re.findall(r"^(?:docker run .* )?mosavid ([a-z-]+ -.*)$", README, re.MULTILINE)


@pytest.fixture
def folder(tmp_path, monkeypatch):
    """A directory with the files that the examples use."""
    for name in ("photo.jpg", "clip.mp4", "song.mp3"):
        (tmp_path / name).touch()
    (tmp_path / "path/to/your/images").mkdir(parents=True)
    monkeypatch.chdir(tmp_path)


def test_commands_were_found():
    assert len(COMMANDS) >= 10


@pytest.mark.parametrize("command", COMMANDS)
def test_example_is_accepted(folder, command):
    name, *arguments = shlex.split(command)
    cli.commands[name].make_context(name, arguments)


def test_every_command_and_option_exists():
    documented = re.findall(r"^\| \[?`([a-z-]+)`(?:\]\(#[a-z-]+\))? \|", README, re.MULTILINE)
    assert set(documented) >= set(cli.commands)
    options = {
        name
        for command in (cli, *cli.commands.values())
        for parameter in command.params
        for name in parameter.opts + parameter.secondary_opts
    }
    assert set(re.findall(r"`(--[a-z-]+)", README)) <= options | {"--help"}


@pytest.mark.parametrize("name", PRESETS)
def test_preset_table(name):
    preset = PRESETS[name]
    columns = r"(\d+)x(\d+)[^|]*\| (\d+) to (\d+) (s|min) \| (.*) \|$"
    row = re.search(rf"^\| `{name}` \| {columns}", README, re.MULTILINE)
    width, height, shortest, longest, unit, style = row.groups()
    factor = 60 if unit == "min" else 1
    assert (int(width), int(height)) == preset.resolution
    assert (int(shortest) * factor, int(longest) * factor) == (
        preset.min_duration,
        preset.max_duration,
    )
    assert style == f"`{preset.animation}`, `{preset.placement_order}`"


def test_choices_are_complete():
    for name in (*RESOLUTIONS, *ANIMATION_TYPES, *PLACEMENT_ORDERS):
        assert f"`{name}`" in README


def test_links_inside_the_page():
    def anchor(title):
        return re.sub(r"[^a-z0-9 -]", "", title.lower()).replace(" ", "-")

    anchors = {anchor(title) for title in re.findall(r"^#+ (.+)$", README, re.MULTILINE)}
    assert set(re.findall(r"(?:\(|href=\")#([a-z0-9-]+)", README)) <= anchors


def test_images_exist():
    root = Path(__file__).parent.parent
    images = re.findall(r"mosavid/main/(docs/[^\s\")]+)", README)
    assert len(images) >= 10
    assert all((root / image).exists() for image in images)
