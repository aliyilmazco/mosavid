# mosavid

[![CI](https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml/badge.svg)](https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](https://github.com/aliyilmazco/mosavid/blob/main/LICENSE)

Turn a photo into a mosaic made of hundreds of small artworks, and watch it being built as a video.

![A painting being rebuilt out of small artworks](https://raw.githubusercontent.com/aliyilmazco/mosavid/main/docs/gifs/satisfying.gif)

- Mosaic images, build videos, timelapses, before/after videos, and video-to-video mosaics
- 7 tile animations, 6 placement orders, 8 presets for Reels, TikTok, 4K and more
- 800 public domain artworks included as tiles, or bring your own images
- Background music and tile sounds, titles, progress bar
- H.264 output that plays in browsers, on phones and in social apps; nothing else to install

## Quick start

```bash
pip install git+https://github.com/aliyilmazco/mosavid.git

mosavid quick-test -i photo.jpg                # 8 second low-res preview
mosavid image -i photo.jpg -o mosaic.png       # just the mosaic
mosavid preset -i photo.jpg --preset short     # vertical video for social media
```

Needs Python 3.10 or newer. [pipx](https://pipx.pypa.io) works too. To run from a clone, use
`pip install -e .`

With Docker:

```bash
docker build -t mosavid .
docker run --rm -v "$PWD:/work" mosavid image -i photo.jpg -o mosaic.png
```

## Commands

Every command takes `--help`. Results go to `data/` unless you pass `--output`.

### `image`: mosaic without a video

```bash
mosavid image -i examples/wheat-field.jpg -o mosaic.png --stride 10
```

![Mosaic image](https://raw.githubusercontent.com/aliyilmazco/mosavid/main/docs/gifs/image.png)

`--stride` is the tile size in pixels of the input image. Smaller tiles show more detail; larger
tiles make the single artworks easier to see.

### `satisfying`: tiles fall into place

```bash
mosavid satisfying -i examples/wheat-field.jpg -o build.mp4 \
  --animation drop_in --order spiral --tiles-per-second 200 --sound-effects
```

The command prints the expected length before it renders. The default is a calm 5 tiles per second,
which is a long video for a detailed mosaic: use a larger `--stride` or more `--tiles-per-second`
for a shorter one.

### `timelapse`: a build with a fixed length

```bash
mosavid timelapse -i examples/wheat-field.jpg -o timelapse.mp4 --duration 15 --adaptive
```

`--adaptive` starts and ends slowly. With `--no-easing` it only speeds up.

![Timelapse video](https://raw.githubusercontent.com/aliyilmazco/mosavid/main/docs/gifs/timelapse.gif)

### `comparison`: before and after

```bash
mosavid comparison -i examples/wheat-field.jpg -o comparison.mp4 --style slider
```

Styles: `wipe`, `fade`, `slide`, `slider`, `side_by_side`

![Comparison video](https://raw.githubusercontent.com/aliyilmazco/mosavid/main/docs/gifs/comparison.gif)

### `preset`: settings for a platform

```bash
mosavid preset -i examples/self-portrait.jpg --preset instagram_reel
```

![Vertical preset video](https://raw.githubusercontent.com/aliyilmazco/mosavid/main/docs/gifs/preset.gif)

| Preset | Video | Length |
|--------|-------|--------|
| `short` | 1080x1920 | 15-60 s |
| `instagram_reel` | 1080x1920 | 15-90 s |
| `tiktok` | 1080x1920 | 10-60 s |
| `standard` | 1920x1080 | 1-3 min |
| `satisfying` | 1920x1080 | 3-10 min |
| `timelapse` | 1920x1080 | 30-60 s |
| `4k_showcase` | 3840x2160, 60 fps | 2-5 min |
| `quick_demo` | 1280x720 | 5-30 s |

The speed adapts to the image, so the video always stays inside this length.

### `video`: every frame becomes a mosaic

```bash
mosavid video -i clip.mp4 -o mosaic.mp4 --stride 10 --overlay-ratio 0.2
```

Keeps the frame rate and the sound. `--overlay-ratio` shows the original in the corner.

### `list-options`

Prints all presets, resolutions, animations and placement orders.

## Common options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--input` | `-i` | Input image or video | required |
| `--output` | `-o` | Output path | `data/...` |
| `--pool` | `-p` | Directory with your own tile images | bundled artworks |
| `--stride` | `-s` | Tile size in pixels (1-500) | `10` |
| `--resolution` | `-r` | Video resolution, or `auto` | `auto` / `1080p` |
| `--fit` | | `pad`, `crop` or `extend`, see below | `pad`, presets `crop` |
| `--music` | `-m` | Background music, looped to the video length | none |
| `--title` | | Title at the start of the video | none |
| `--progress` | | Show a progress bar in the video | off |

`mosavid --verbose <command>` and `mosavid --quiet <command>` change how much is logged.

**Resolutions:** `auto` (same as the mosaic), `360p`, `480p`, `720p`, `1080p`, `1440p`, `4k`,
`shorts` (1080x1920), `square` (1080x1080)

**Fit:** images are never stretched. When the image and the video have different shapes, `pad` adds
dark bars, `crop` fills the frame with the center of the image, and `extend` continues the edges of
the image as mosaic. `satisfying` and `image` can also extend an image with `--aspect-ratio 16:9`,
`9:16` or `1:1`.

**Animations:** `drop_in`, `fade_in`, `slide_in`, `pop`, `scale_up`, `rotate_in`, `none`

**Placement orders:** `row_by_row`, `column_by_column`, `random`, `spiral`, `center_out`, `diagonal`

## Your own tiles

```bash
mosavid image -i photo.jpg --pool /path/to/your/images
```

The directory needs `.jpg`, `.png` or `.webp` files. A hundred images are a good start; the more
different colors they have, the closer the mosaic gets to the photo. Tiles are squares, so square
images look best.

## Image credits

All images are public domain works released under
[CC0](https://creativecommons.org/publicdomain/zero/1.0/).

- **Tiles:** 800 works from the
  [Art Institute of Chicago](https://www.artic.edu/open-access/open-access-images), each listed
  with title, artist and link in
  [CREDITS.csv](https://github.com/aliyilmazco/mosavid/blob/main/mosavid/tiles/CREDITS.csv).
  `scripts/build_pool.py` rebuilds the collection.
- **Examples:** [Wheat Field with Cypresses](https://www.metmuseum.org/art/collection/search/436535)
  (1889) and [Self-Portrait with a Straw Hat](https://www.metmuseum.org/art/collection/search/436532)
  (1887) by Vincent van Gogh, from
  [The Metropolitan Museum of Art](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access).

## Contributing

See [CONTRIBUTING.md](https://github.com/aliyilmazco/mosavid/blob/main/CONTRIBUTING.md).

## License

The code is available under the
[MIT License](https://github.com/aliyilmazco/mosavid/blob/main/LICENSE).
