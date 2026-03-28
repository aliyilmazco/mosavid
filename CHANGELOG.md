# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]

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
