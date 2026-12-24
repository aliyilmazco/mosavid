<h1 align="center">mosavid</h1>

<p align="center">
  <strong>Rebuild a photo out of hundreds of small artworks, and watch it happen as a video.</strong><br>
  A command line tool for photomosaic images, build videos, timelapses, before/after clips and video-to-video mosaics.
</p>

<p align="center">
  <a href="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://pypi.org/project/mosavid/"><img alt="PyPI" src="https://img.shields.io/pypi/v/mosavid"></a>
  <img alt="Python 3.10 to 3.14" src="https://img.shields.io/badge/python-3.10%20to%203.14-blue">
  <img alt="Linux, macOS, Windows" src="https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey">
  <a href="https://github.com/aliyilmazco/mosavid/blob/main/LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-green"></a>
</p>

<p align="center">
  <b>English</b> ·
  <a href="https://github.com/aliyilmazco/mosavid/blob/main/docs/i18n/README.tr.md">Türkçe</a> ·
  <a href="https://github.com/aliyilmazco/mosavid/blob/main/docs/i18n/README.es.md">Español</a> ·
  <a href="https://github.com/aliyilmazco/mosavid/blob/main/docs/i18n/README.de.md">Deutsch</a> ·
  <a href="https://github.com/aliyilmazco/mosavid/blob/main/docs/i18n/README.fr.md">Français</a> ·
  <a href="https://github.com/aliyilmazco/mosavid/blob/main/docs/i18n/README.pt-BR.md">Português (Brasil)</a> ·
  <a href="https://github.com/aliyilmazco/mosavid/blob/main/docs/i18n/README.ru.md">Русский</a> ·
  <a href="https://github.com/aliyilmazco/mosavid/blob/main/docs/i18n/README.zh-CN.md">简体中文</a> ·
  <a href="https://github.com/aliyilmazco/mosavid/blob/main/docs/i18n/README.ja.md">日本語</a> ·
  <a href="https://github.com/aliyilmazco/mosavid/blob/main/docs/i18n/README.ko.md">한국어</a>
</p>

<p align="center">
  <img alt="Hokusai's Great Wave being rebuilt out of small artworks in a spiral" src="https://raw.githubusercontent.com/aliyilmazco/mosavid/main/docs/gifs/satisfying.gif">
</p>

<p align="center">
  <a href="#installation">Installation</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#commands">Commands</a> ·
  <a href="#styling">Styling</a> ·
  <a href="#your-own-tiles">Your own tiles</a> ·
  <a href="#python-api">Python API</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#troubleshooting">Troubleshooting</a>
</p>

## Features

- **Six kinds of output:** mosaic images, build videos, timelapses, comparisons, platform presets and
  video-to-video mosaics
- **Ready to use:** 800 public domain artworks are included as tiles, or bring your own images
- **Made for sharing:** eight presets for Shorts, Reels, TikTok, 1080p and 4K that always keep their
  length limit
- **Control over the look:** 6 tile animations, 6 placement orders, 5 comparison styles, any tile size
- **Sound:** background music that is looped and faded to fit, and a soft sound for every placed tile
- **Never distorted:** images are padded, cropped or extended to the video shape, but not stretched
- **Plays everywhere:** H.264 and AAC files for browsers, phones and social apps
- **Nothing else to install:** ffmpeg comes with the package

## Installation

mosavid needs Python 3.10 or newer and runs on Linux, macOS and Windows.

```bash
pip install mosavid
```

To keep it apart from your other packages, use [pipx](https://pipx.pypa.io):

```bash
pipx install mosavid
```

<details>
<summary><strong>Docker</strong></summary>

```bash
git clone https://github.com/aliyilmazco/mosavid.git
docker build -t mosavid mosavid
docker run --rm -v "$PWD:/work" mosavid image -i photo.jpg -o mosaic.png
```

The current directory is mounted as `/work`, so input and output paths are relative to it.

</details>

<details>
<summary><strong>From source</strong></summary>

```bash
git clone https://github.com/aliyilmazco/mosavid.git
cd mosavid
pip install -e ".[dev]"
```

</details>

## Quick start

```bash
# See if you like it: 8 seconds of low-resolution video, rendered in about a second
mosavid quick-test -i photo.jpg -o test.mp4

# Only the mosaic, as an image
mosavid image -i photo.jpg -o mosaic.png

# A vertical video for social media, with tile sounds and your own music
mosavid preset -i photo.jpg --preset short --music song.mp3 -o short.mp4
```

No photo at hand? The Great Wave and the Mona Lisa are in
[`examples/`](https://github.com/aliyilmazco/mosavid/tree/main/examples).

## Commands

| Command | Result |
|---------|--------|
| [`image`](#image) | A mosaic as PNG or JPEG |
| [`satisfying`](#satisfying) | Tiles fall into place one by one |
| [`timelapse`](#timelapse) | A build that takes exactly as long as you say |
| [`comparison`](#comparison) | The original and the mosaic in one video |
| [`preset`](#preset) | Ready-made settings for a platform |
| [`video`](#video) | Every frame of a video becomes a mosaic |
| `quick-test` | A small preview, to check an image and its tiles |
| `list-options` | All presets, resolutions, animations and orders |

`mosavid <command> --help` lists every option with its default. Results go to `data/` unless you pass
`--output`.

### `image`

```bash
mosavid image -i photo.jpg -o mosaic.png --stride 10
```

![Mosaic of the Great Wave made of small artworks](https://raw.githubusercontent.com/aliyilmazco/mosavid/main/docs/gifs/image.png)

`--aspect-ratio 16:9`, `9:16` or `1:1` extends the image to another shape and fills the new area with
mosaic.

### `satisfying`

```bash
mosavid satisfying -i photo.jpg -o build.mp4 \
  --stride 20 --tiles-per-second 200 --order spiral
```

| Option | Description | Default |
|--------|-------------|---------|
| `--tiles-per-second`, `-t` | Speed of the build (0.1 to 1000) | `5` |
| `--animation`, `-a` | How a tile arrives, see [Animations](#animations) | `drop_in` |
| `--order` | Which tile comes next, see [Placement orders](#placement-orders) | `row_by_row` |
| `--sound-effects` | Play a soft sound when tiles land | off |
| `--easing`, `--no-easing` | Slow start and end, or a constant speed | on |
| `--fps` | Frames per second (1 to 120) | `30` |

The expected length is printed before rendering starts. The default speed is calm: a 1500x1000 photo
has 15,000 tiles of 10 pixels, which takes 50 minutes of video. Use larger tiles or a higher speed
for a shorter one, or let a [preset](#preset) choose the speed.

### `timelapse`

```bash
mosavid timelapse -i photo.jpg -o timelapse.mp4 \
  --duration 15 --adaptive --order diagonal
```

![Timelapse of the mosaic being built diagonally](https://raw.githubusercontent.com/aliyilmazco/mosavid/main/docs/gifs/timelapse.gif)

| Option | Description | Default |
|--------|-------------|---------|
| `--duration`, `-d` | Length of the video in seconds | `30` |
| `--order` | Which tile comes next | `row_by_row` |
| `--adaptive` | Start and end slowly; with `--no-easing` it only speeds up | off |

### `comparison`

```bash
mosavid comparison -i photo.jpg -o comparison.mp4 --style slider
```

![A slider moving between the original picture and the mosaic](https://raw.githubusercontent.com/aliyilmazco/mosavid/main/docs/gifs/comparison.gif)

| Option | Description | Default |
|--------|-------------|---------|
| `--style` | `wipe`, `fade`, `slide`, `slider` or `side_by_side` | `wipe` |
| `--hold-time` | Seconds that each image is shown | `3` |
| `--transition-time` | Seconds from one image to the other | `2` |

### `preset`

```bash
mosavid preset -i photo.jpg -o reel.mp4 --preset instagram_reel
```

<img align="right" width="200" alt="Vertical video of the Mona Lisa being built from the center" src="https://raw.githubusercontent.com/aliyilmazco/mosavid/main/docs/gifs/preset.gif">

| Preset | Video | Length | Animation, order |
|--------|-------|--------|------------------|
| `short` | 1080x1920 | 15 to 60 s | `pop`, `random` |
| `instagram_reel` | 1080x1920 | 15 to 90 s | `pop`, `center_out` |
| `tiktok` | 1080x1920 | 10 to 60 s | `slide_in`, `random` |
| `standard` | 1920x1080 | 1 to 3 min | `drop_in`, `row_by_row` |
| `satisfying` | 1920x1080 | 3 to 10 min | `fade_in`, `spiral` |
| `timelapse` | 1920x1080 | 30 to 60 s | `none`, `row_by_row` |
| `4k_showcase` | 3840x2160, 60 fps | 2 to 5 min | `fade_in`, `row_by_row` |
| `quick_demo` | 1280x720 | 5 to 30 s | `none`, `row_by_row` |

The speed adapts to the number of tiles, so the video always stays inside this length. All presets
except `timelapse` and `quick_demo` have tile sounds.

<br clear="right">

### `video`

```bash
mosavid video -i clip.mp4 -o mosaic.mp4 --stride 12 --overlay-ratio 0.3
```

![A moving mosaic with the original video in the corner](https://raw.githubusercontent.com/aliyilmazco/mosavid/main/docs/gifs/video.gif)

The frame rate and the sound of the input are kept. `--overlay-ratio` shows the original in the
corner, up to half the size of the frame.

## Styling

### Tile size

`--stride` is the size of a tile in pixels of the input image. Small tiles show more detail, large
tiles make the single artworks visible.

![The face of the Mona Lisa with tiles of 8, 16 and 32 pixels](https://raw.githubusercontent.com/aliyilmazco/mosavid/main/docs/gifs/strides.png)

### Animations

![All tile animations next to each other](https://raw.githubusercontent.com/aliyilmazco/mosavid/main/docs/gifs/animations.gif)

`drop_in`, `fade_in`, `slide_in`, `pop`, `scale_up` and `rotate_in`, shown here with large tiles and in
slow motion. `none` places tiles without a movement.

### Placement orders

![All placement orders next to each other](https://raw.githubusercontent.com/aliyilmazco/mosavid/main/docs/gifs/orders.gif)

`row_by_row`, `column_by_column`, `random`, `spiral`, `center_out` and `diagonal`.

### Video shape

A landscape photo does not fill a vertical video. `--fit` decides what happens:

![A landscape picture in a vertical video: with bars, cropped and extended](https://raw.githubusercontent.com/aliyilmazco/mosavid/main/docs/gifs/fit.png)

| Value | Effect |
|-------|--------|
| `pad` | Shows the whole image between dark bars. The default, except for presets |
| `crop` | Fills the frame with the center of the image. The default for presets |
| `extend` | Shows the whole image and continues its edges as mosaic |

### Shared options

| Option | Description | Available in |
|--------|-------------|--------------|
| `--input`, `-i` | Input image or video | all |
| `--output`, `-o` | Output path: `.mp4`, `.mov`, `.m4v` or `.mkv` for videos, `.png` or `.jpg` for images | all |
| `--pool`, `-p` | Directory with your own tiles | all |
| `--stride`, `-s` | Tile size in pixels, 1 to 500 (default `10`) | all but `preset` and `quick-test` |
| `--resolution`, `-r` | Size of the video | `satisfying`, `timelapse`, `comparison` |
| `--fit` | See [Video shape](#video-shape) | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--music`, `-m` | Music file, looped to the length of the video and faded in and out | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--title` | Text at the start of the video | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--progress` | Progress bar with speed and remaining time inside the video | `satisfying`, `timelapse` |

**Resolutions:** `360p`, `480p`, `720p`, `1080p`, `1440p`, `4k`, `shorts` (1080x1920), `square`
(1080x1080) and `auto`, which follows the mosaic and stops at 4K.

`mosavid --quiet <command>` prints only errors, `mosavid --verbose <command>` prints more.

## Your own tiles

```bash
mosavid image -i photo.jpg -o mosaic.png --pool path/to/your/images
```

The directory needs `.jpg`, `.jpeg`, `.png` or `.webp` files. What makes a good collection:

- **Many colors.** Every tile is chosen by its average color. A few hundred images from very dark to
  very bright, with some strong colors, come close to any photo.
- **Simple images.** At 10 to 30 pixels only strong shapes stay recognizable. Tiles are squares cut
  from the center, so the subject belongs in the middle.

[`scripts/build_pool.py`](https://github.com/aliyilmazco/mosavid/blob/main/scripts/build_pool.py) is
how the bundled collection was made.

## Python API

The command line is a thin layer over classes that you can use directly:

```python
from mosavid.config.settings import BUNDLED_POOL
from mosavid.core.component_loader import ComponentLoader
from mosavid.core.images import read_image, write_image
from mosavid.core.mosaic_engine import MosaicEngine
from mosavid.core.tile_matcher import TileMatcher
from mosavid.generators.base_generator import VideoConfig
from mosavid.generators.timelapse_generator import TimelapseVideoGenerator

tiles = ComponentLoader(BUNDLED_POOL, tile_size=16)
tiles.load_components()

photo = read_image("photo.jpg")
engine = MosaicEngine(photo, tiles, TileMatcher(tiles.avg_colors), stride=16)

write_image("mosaic.png", engine.generate_mosaic())

config = VideoConfig(width=1080, height=1920, fps=30, output_path="build.mp4")
TimelapseVideoGenerator(engine, config, duration_seconds=10).generate()
```

Images are NumPy arrays in OpenCV's BGR order. The internal modules can still change between minor
versions, so pin the version if you build on them.

## How it works

1. **Load the tiles.** Every image of the pool is cropped to a square and scaled to the tile size, and
   its average color is stored.
2. **Split the photo.** The photo becomes a grid of cells of `--stride` pixels. Edge pixels that do
   not fill a whole cell are dropped.
3. **Match.** Each cell gets the tile whose average color is closest (Euclidean distance).
4. **Animate.** The generators place the tiles over time on a clean canvas. The last frame of the
   build is exactly the static mosaic.
5. **Encode.** Frames go straight into ffmpeg as H.264 with BT.709 colors. Music and tile sounds are
   mixed in, and only a complete file appears at the output path.

<details>
<summary><strong>Project layout</strong></summary>

```text
mosavid/
  cli.py         commands and options
  media.py       reading, encoding and audio with ffmpeg
  core/          tile loading, color matching, mosaic, image shapes
  generators/    satisfying, timelapse and comparison videos
  effects/       tile animations, transitions, titles, progress bar
  audio/         music and tile sounds
  config/        presets, resolutions, defaults
  tiles/         bundled artworks and their credits
scripts/         rebuild the tile collection and the images of this page
tests/           test suite
```

</details>

### Speed

Measured on an Apple M6 with the
[1500x1000 example](https://github.com/aliyilmazco/mosavid/blob/main/examples/great-wave.jpg):

| Command | Time |
|---------|------|
| `image`, 15,000 tiles | 0.5 s |
| `quick-test`, 8 s of video | 0.6 s |
| `timelapse --duration 15` at 1080p | 3 s |
| `timelapse --duration 15` at 4K | 12 s |
| `preset short`, 60 s of video | 7 s |
| `video`, 5 s at 1080p and 30 fps | 21 s |

## Troubleshooting

<details>
<summary><strong>The video is very long</strong></summary>

The length of a `satisfying` video is the number of tiles divided by `--tiles-per-second`. Raise
`--stride` or `--tiles-per-second`, or use `timelapse --duration` or a `preset`, which keep a fixed
length.

</details>

<details>
<summary><strong>The same tile appears again and again</strong></summary>

An even area such as a clear sky has one color, and the closest tile is the same every time. A pool
with more images close to that color gives more variety.

</details>

<details>
<summary><strong>The colors look flat or wrong</strong></summary>

The pool has no tile near the missing colors. Add images with strong colors, or images that are very
dark or very bright.

</details>

<details>
<summary><strong>The mosaic is hard to recognize</strong></summary>

The tiles are too large for the image. Lower `--stride`, or start with a larger photo. As a rule of
thumb, at least 80 tiles along the longer side are needed to recognize a face.

</details>

<details>
<summary><strong>"Unknown file type"</strong></summary>

The output path decides the format. Use `.mp4`, `.mov`, `.m4v` or `.mkv` for videos, and `.png` or
`.jpg` for images.

</details>

<details>
<summary><strong>Letters are missing in titles</strong></summary>

The title needs an installed font that has its letters. On Linux, install one with
`apt install fonts-dejavu-core`, or with `apt install fonts-noto-cjk` for Chinese, Japanese and
Korean. The Docker image has DejaVu Sans.

</details>

Something else? Please
[open an issue](https://github.com/aliyilmazco/mosavid/issues/new/choose).

## Contributing

Bug reports, ideas and pull requests are welcome.
[CONTRIBUTING.md](https://github.com/aliyilmazco/mosavid/blob/main/CONTRIBUTING.md) explains the setup
and the checks, and [CHANGELOG.md](https://github.com/aliyilmazco/mosavid/blob/main/CHANGELOG.md) lists
what changed in each version.

## Image credits

All images show works in the public domain.

- **Tiles:** 800 works from the
  [Art Institute of Chicago](https://www.artic.edu/open-access/open-access-images), released under
  [CC0](https://creativecommons.org/publicdomain/zero/1.0/) and listed with title, artist and link in
  [CREDITS.csv](https://github.com/aliyilmazco/mosavid/blob/main/mosavid/tiles/CREDITS.csv)
- **The Great Wave** by Katsushika Hokusai:
  [The Metropolitan Museum of Art](https://www.metmuseum.org/art/collection/search/45434), CC0
- **Mona Lisa** by Leonardo da Vinci:
  [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Mona_Lisa,_by_Leonardo_da_Vinci,_from_C2RMF_retouched.jpg),
  public domain

## License

[MIT](https://github.com/aliyilmazco/mosavid/blob/main/LICENSE)
