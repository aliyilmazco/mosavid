# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]

## [1.1.2] - 2026-12-24

### Added

- The README in nine more languages: Turkish, Spanish, German, French, Portuguese, Russian, Chinese,
  Japanese and Korean

### Changed

- The examples are now The Great Wave by Hokusai and the Mona Lisa, and all images of the README show
  them

### Fixed

- `--title` shows Chinese, Japanese and Korean instead of empty boxes, if a font for them is installed
- Long titles without spaces are wrapped instead of leaving the frame

## [1.1.1] - 2026-12-24

### Added

- A complete README with every option, visual overviews, a Python example and troubleshooting
- `--help` shows the default of every option
- `scripts/render_docs.py` renders the images of the README

### Changed

- Tile images that are not square are cropped to their center instead of being squeezed

### Fixed

- `preset --output` checks the file type and never replaces the input, like the other commands

## [1.1.0] - 2026-12-24

The first version that works right after installing it. All bundled images are public domain.

### Added

- 800 CC0 artworks from the Art Institute of Chicago as bundled tiles, with a credits list
- `--fit pad|crop|extend` decides what happens when the image and the video have different shapes
- `--sound-effects` now really plays a sound for the placed tiles
- Presets with an intro and outro show the original image before and after the build
- `satisfying` and `preset` print the expected video length before rendering
- `.webp` tiles, and tile files with upper-case extensions on Linux
- `python -m mosavid`
- CI on Linux, macOS and Windows with Python 3.10 to 3.14, including the built package and Docker

### Changed

- Videos are H.264 instead of MPEG-4 Part 2, so they play in browsers and social apps
- All modules moved into the `mosavid` package (`core` is now `mosavid.core`, and so on)
- The default tile pool is part of the package instead of a `face` directory next to it
- `opencv-python-headless` replaces `opencv-python`, and ffmpeg is used directly instead of moviepy
- `video` is much faster
- `--resolution auto` stops at 4K, because phones cannot play larger videos
- Python 3.10 or newer is required

### Fixed

- The installed `mosavid` command failed with `No module named 'cli'`
- Animated tiles left traces, so finished `drop_in`, `slide_in` and `pop` videos did not show the mosaic
- Presets ran for up to 87 minutes instead of their stated length, `quick-test` for 47 seconds
- Speeds above 5 tiles per second were ignored when an animation was used
- `timelapse --duration` missed the requested length
- Images were stretched when the video had a different shape
- `--music` was silently skipped with moviepy 2, and a missing music file was ignored
- `timelapse` and `comparison` crashed with `--resolution auto`
- `video` rounded 29.97 fps down to 29, dropped the sound, and drifted with recordings from phones
- HD videos were not tagged with their color space, so players showed slightly wrong colors
- Titles were tiny on Linux and in Docker, and long titles were cut off
- `image` could overwrite the input photo
- Paths with letters outside ASCII on Windows
- `--quiet` still printed messages and progress bars
- The progress bar showed the time of the rendering, not of the video
- The original and the mosaic did not line up in comparison videos
- Expected errors are short messages instead of tracebacks, and failed runs leave no broken files
- The Docker image could not be built on current Debian

### Removed

- The previous tile pool and example images, replaced by public domain works
- The legacy scripts in `examples/`

## [1.0.0] - 2026-03-28

### Added

- `video` command for video-to-video mosaic conversion (frame-by-frame processing)
- `image` command for generating static mosaic images (PNG) without video
- `--verbose` (`-v`) and `--quiet` (`-q`) global CLI flags for logging control
- Input validation with `click.IntRange`/`FloatRange` for stride, fps, duration, tiles-per-second
- Helper methods in `BaseVideoGenerator`: `_create_video_writer()`, `_create_canvas()`, `_place_tile()`
- Stride validation in `MosaicEngine` (raises error if stride is too large for image)
- Pool directory existence check in `ComponentLoader`
- Improved input image error messages (file-not-found vs unreadable)
- Output directory auto-creation in video writer
- Debug logging for skipped images during pool loading
- Pre-compiled distance function in `TileMatcher` for better performance

### Changed

- All source code translated from Turkish to English (docstrings, comments, CLI text)
- CLI entry point renamed from `youtube_generator.py` to `cli.py`
- Version fixed to 0.1.0 (was inconsistently 1.0.0 in CLI)
- Aspect ratio handling refactored from 3 duplicated blocks to single dictionary lookup
- Generators refactored to use shared base class methods
- `print()` calls replaced with `logging` module throughout library code
- Bare `except:` clauses replaced with specific exception types
- Test suite expanded from 229 to 234 tests

### Removed

- `requirements.txt` (redundant with pyproject.toml)
- `remove.py` utility script (hardcoded paths, single-use)
- Legacy scripts moved to `examples/` directory

## [0.1.0] - 2024-12-26

### Added

- Core photomosaic engine with 6 tile placement algorithms (row-by-row, column, random, spiral, center-out, diagonal)
- 3 video generators: satisfying/ASMR, timelapse, comparison
- 7 animation types with 5 easing functions (drop-in, fade-in, slide-in, pop, scale-up, rotate-in, none)
- 8 video presets (Short, Standard, Satisfying, Timelapse, Instagram Reel, TikTok, 4K Showcase, Quick Demo)
- Progress indicators with 6 visual themes (modern, neon, ocean, minimal, fire, glass)
- Text overlay system with custom font support
- Audio management (background music and sound effects)
- Aspect ratio handling (16:9, 9:16, 1:1) with edge-extend, blur, and color fill modes
- CLI interface with Click framework
- Project packaging with pyproject.toml (hatchling)
- Comprehensive test suite
- Dockerfile for containerized usage
