# Contributing to mosavid

Thanks for your interest in contributing! This guide will help you get started.

## Development Setup

```bash
# Fork and clone the repo
git clone https://github.com/<your-username>/mosavid.git
cd mosavid

# Install in editable mode with dev dependencies
pip install -e ".[dev]"

# Install pre-commit hooks
pip install pre-commit
pre-commit install
```

## Running Tests

```bash
pytest
pytest --cov -v  # with coverage
```

## Linting

We use [Ruff](https://docs.astral.sh/ruff/) for linting and formatting.

```bash
ruff check .       # lint
ruff format .      # format
```

Pre-commit hooks will run these automatically before each commit.

## Code Style

- Ruff defaults (no custom config beyond what's in `pyproject.toml`)
- Add type hints for all new code
- Keep functions focused and docstrings clear

## Project Layout

| Path | Contents |
|------|----------|
| `mosavid/cli.py` | Commands and options |
| `mosavid/media.py` | Reading, encoding and audio with ffmpeg |
| `mosavid/core/` | Tile loading, color matching, the mosaic, image shapes |
| `mosavid/generators/` | One generator per kind of video |
| `mosavid/effects/` | Tile animations, transitions, titles, progress bar |
| `mosavid/audio/` | Music and tile sounds |
| `mosavid/config/` | Presets, resolutions, defaults |

To add an animation, extend `AnimationType` and `TileAnimator` in `effects/animations.py`. The tests
then check on their own that it leaves no trace on the finished mosaic. A new placement order belongs
into `core/mosaic_engine.py` and `PLACEMENT_ORDERS`, a new preset into `config/presets.py`.

## Documentation

`tests/test_readme.py` compares the README with the program: every command, option, preset and choice
has to exist, and every choice has to be documented.

`docs/i18n` holds the translations of the README. A test makes sure that they have the same commands,
options, tables and images, so a change to `README.md` belongs into them as well.

The images of the README are rendered by the program itself. Run this after a change that is visible:

```bash
python scripts/render_docs.py            # everything, takes about 20 seconds
python scripts/render_docs.py orders     # only docs/gifs/orders.gif
```

## Tile Images

Only images that may be redistributed can be added to `mosavid/tiles`. `scripts/build_pool.py`
downloads CC0 works and writes the matching `CREDITS.csv`.

## Releases

1. Set the version in `mosavid/__init__.py` and add its section to `CHANGELOG.md`
2. Merge to `main` and wait for CI
3. Create the GitHub release with the tag `vX.Y.Z`
4. Publish it to PyPI: `gh workflow run release.yml --ref vX.Y.Z`

## Submitting Changes

1. Fork the repository
2. Create a feature branch (`git checkout -b my-feature`)
3. Make your changes with tests
4. Ensure `ruff check .` and `pytest` pass
5. Commit with a clear message
6. Open a PR against `main`

## Reporting Issues

- Use the [bug report template](https://github.com/aliyilmazco/mosavid/issues/new?template=bug_report.yml) for bugs
- Use the [feature request template](https://github.com/aliyilmazco/mosavid/issues/new?template=feature_request.yml) for ideas
- Search existing issues before opening a new one
- Include Python version, OS, and steps to reproduce for bugs
