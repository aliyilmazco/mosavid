<h1 align="center">mosavid</h1>

<p align="center">
  <strong>用数百幅小型艺术作品重新拼出一张照片，并以视频展现整个过程。</strong><br>
  一款命令行工具，用于制作照片马赛克、拼贴过程视频、延时视频、前后对比短片，以及由视频生成的马赛克视频。
</p>

<p align="center">
  <a href="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://pypi.org/project/mosavid/"><img alt="PyPI" src="https://img.shields.io/pypi/v/mosavid"></a>
  <img alt="Python 3.10 至 3.14" src="https://img.shields.io/badge/python-3.10%20to%203.14-blue">
  <img alt="Linux, macOS, Windows" src="https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey">
  <a href="../../LICENSE"><img alt="MIT 许可证" src="https://img.shields.io/badge/license-MIT-green"></a>
</p>

<p align="center">
  <a href="../../README.md">English</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.pt-BR.md">Português (Brasil)</a> ·
  <a href="README.ru.md">Русский</a> ·
  <b>简体中文</b> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <img alt="葛饰北斋的《神奈川冲浪里》由小幅艺术作品按螺旋顺序重新拼成" src="../gifs/satisfying.gif">
</p>

<p align="center">
  <a href="#安装">安装</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="#命令">命令</a> ·
  <a href="#外观">外观</a> ·
  <a href="#使用自己的图块">使用自己的图块</a> ·
  <a href="#python-api">Python API</a> ·
  <a href="#工作原理">工作原理</a> ·
  <a href="#疑难解答">疑难解答</a>
</p>

## 功能

- **六种输出：** 马赛克图片、拼贴过程视频、延时视频、对比视频、平台预设，以及由视频生成的马赛克视频
- **开箱即用：** 自带 800 幅公有领域艺术作品作为图块，也可以使用自己的图片
- **适合分享：** 八种预设，适用于 Shorts、Reels、TikTok、1080p 和 4K，始终不超过各自的时长限制
- **外观可控：** 6 种图块动画、6 种放置顺序、5 种对比样式，图块大小任选
- **声音：** 背景音乐会按视频长度循环并淡入淡出，每放置一个图块都有轻柔的音效
- **不会变形：** 图片会按视频比例加边、裁剪或扩展，但不会被拉伸
- **随处播放：** 生成 H.264 和 AAC 文件，适用于浏览器、手机和社交应用
- **无需安装其他软件：** 软件包已包含 ffmpeg

## 安装

mosavid 需要 Python 3.10 或更高版本，可在 Linux、macOS 和 Windows 上运行。

```bash
pip install mosavid
```

如果想与其他软件包隔离，请使用 [pipx](https://pipx.pypa.io)：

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

当前目录会挂载为 `/work`，因此输入和输出路径都相对于该目录。

</details>

<details>
<summary><strong>从源码安装</strong></summary>

```bash
git clone https://github.com/aliyilmazco/mosavid.git
cd mosavid
pip install -e ".[dev]"
```

</details>

## 快速开始

```bash
# 先试试效果：8 秒低分辨率视频，大约一秒即可完成
mosavid quick-test -i photo.jpg -o test.mp4

# 只生成马赛克图片
mosavid image -i photo.jpg -o mosaic.png

# 用于社交媒体的竖屏视频，带图块音效和自己的音乐
mosavid preset -i photo.jpg --preset short --music song.mp3 -o short.mp4
```

手边没有照片？[`examples/`](../../examples) 中有《神奈川冲浪里》和《蒙娜丽莎》。

## 命令

| 命令 | 结果 |
|---------|--------|
| [`image`](#image) | PNG 或 JPEG 格式的马赛克图片 |
| [`satisfying`](#satisfying) | 图块逐个落到位置上 |
| [`timelapse`](#timelapse) | 拼贴过程的时长与你指定的完全一致 |
| [`comparison`](#comparison) | 原图和马赛克出现在同一个视频中 |
| [`preset`](#preset) | 针对某个平台的现成设置 |
| [`video`](#video) | 视频的每一帧都变成由图块拼成的马赛克画 |
| `quick-test` | 小尺寸预览，用来检查图片和图块 |
| `list-options` | 所有预设、分辨率、动画和顺序 |

`mosavid <command> --help` 会列出所有选项及其默认值。如果不指定 `--output`，结果会保存到 `data/`。

### `image`

```bash
mosavid image -i photo.jpg -o mosaic.png --stride 10
```

![由小幅艺术作品拼成的《神奈川冲浪里》马赛克](../gifs/image.png)

`--aspect-ratio 16:9`、`9:16` 或 `1:1` 会把图片扩展为其他比例，并用马赛克填充新增区域。

### `satisfying`

```bash
mosavid satisfying -i photo.jpg -o build.mp4 \
  --stride 20 --tiles-per-second 200 --order spiral
```

| 选项 | 说明 | 默认值 |
|--------|-------------|---------|
| `--tiles-per-second`, `-t` | 拼贴速度（`0.1` 到 `1000`） | `5` |
| `--animation`, `-a` | 图块的出现方式，参见[动画](#动画) | `drop_in` |
| `--order` | 下一个放置哪个图块，参见[放置顺序](#放置顺序) | `row_by_row` |
| `--sound-effects` | 图块落下时播放轻柔的音效 | 关 |
| `--easing`, `--no-easing` | 开头和结尾放慢，或保持匀速 | 开 |
| `--fps` | 每秒帧数（1 到 120） | `30` |

渲染开始前会显示预计时长。默认速度比较舒缓：一张 1500x1000 的照片包含 15,000 个 10 像素的图块，视频长达 50 分钟。想要更短的视频，可以使用更大的图块或更快的速度，也可以让[预设](#preset)来决定速度。

### `timelapse`

```bash
mosavid timelapse -i photo.jpg -o timelapse.mp4 \
  --duration 15 --adaptive --order diagonal
```

![沿对角线拼成马赛克的延时视频](../gifs/timelapse.gif)

| 选项 | 说明 | 默认值 |
|--------|-------------|---------|
| `--duration`, `-d` | 视频时长（秒） | `30` |
| `--order` | 下一个放置哪个图块 | `row_by_row` |
| `--adaptive` | 开头和结尾较慢；加上 `--no-easing` 后只会不断加速 | 关 |

### `comparison`

```bash
mosavid comparison -i photo.jpg -o comparison.mp4 --style slider
```

![滑块在原图和马赛克之间移动](../gifs/comparison.gif)

| 选项 | 说明 | 默认值 |
|--------|-------------|---------|
| `--style` | `wipe`、`fade`、`slide`、`slider` 或 `side_by_side` | `wipe` |
| `--hold-time` | 每张图片显示的秒数 | `3` |
| `--transition-time` | 从一张图片过渡到另一张的秒数 | `2` |

### `preset`

```bash
mosavid preset -i photo.jpg -o reel.mp4 --preset instagram_reel
```

<img align="right" width="200" alt="《蒙娜丽莎》从中心开始拼成的竖屏视频" src="../gifs/preset.gif">

| 预设 | 视频 | 时长 | 动画、顺序 |
|--------|-------|--------|------------------|
| `short` | 1080x1920 | 15 至 60 秒 | `pop`, `random` |
| `instagram_reel` | 1080x1920 | 15 至 90 秒 | `pop`, `center_out` |
| `tiktok` | 1080x1920 | 10 至 60 秒 | `slide_in`, `random` |
| `standard` | 1920x1080 | 1 至 3 分钟 | `drop_in`, `row_by_row` |
| `satisfying` | 1920x1080 | 3 至 10 分钟 | `fade_in`, `spiral` |
| `timelapse` | 1920x1080 | 30 至 60 秒 | `none`, `row_by_row` |
| `4k_showcase` | 3840x2160, 60 fps | 2 至 5 分钟 | `fade_in`, `row_by_row` |
| `quick_demo` | 1280x720 | 5 至 30 秒 | `none`, `row_by_row` |

速度会根据图块数量自动调整，因此视频始终在这个时长范围内。除 `timelapse` 和 `quick_demo` 外，所有预设都带图块音效。

<br clear="right">

### `video`

```bash
mosavid video -i clip.mp4 -o mosaic.mp4 --stride 12 --overlay-ratio 0.3
```

![角落里显示原视频的动态马赛克](../gifs/video.gif)

输入视频的帧率和声音会保留。`--overlay-ratio` 会在角落显示原视频，最大为画面的一半。

## 外观

### 图块大小

`--stride` 是图块的大小，以输入图片的像素为单位。小图块能呈现更多细节，大图块则能看清每一幅作品。

![分别用 8、16 和 32 像素图块拼成的蒙娜丽莎面部](../gifs/strides.png)

### 动画

![所有图块动画并排展示](../gifs/animations.gif)

`drop_in`、`fade_in`、`slide_in`、`pop`、`scale_up` 和 `rotate_in`，这里用大图块和慢动作展示。`none` 会直接放置图块，没有动画。

### 放置顺序

![所有放置顺序并排展示](../gifs/orders.gif)

`row_by_row`、`column_by_column`、`random`、`spiral`、`center_out` 和 `diagonal`。

### 视频比例

横向照片无法填满竖屏视频。`--fit` 决定如何处理：

![竖屏视频中的横向图片：加边、裁剪和扩展](../gifs/fit.png)

| 值 | 效果 |
|-------|--------|
| `pad` | 在深色边条之间显示完整图片。除预设外，这是默认值 |
| `crop` | 用图片的中心部分填满画面。预设默认使用此值 |
| `extend` | 显示完整图片，并用马赛克延续其边缘 |

### 通用选项

| 选项 | 说明 | 适用命令 |
|--------|-------------|--------------|
| `--input`, `-i` | 输入图片或视频 | 全部 |
| `--output`, `-o` | 输出路径：视频用 `.mp4`、`.mov`、`.m4v` 或 `.mkv`，图片用 `.png` 或 `.jpg` | 全部 |
| `--pool`, `-p` | 存放自己图块的目录 | 全部 |
| `--stride`, `-s` | 图块大小（像素），1 到 500（默认 `10`） | 除 `preset` 和 `quick-test` 外的全部命令 |
| `--resolution`, `-r` | 视频尺寸 | `satisfying`, `timelapse`, `comparison` |
| `--fit` | 参见[视频比例](#视频比例) | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--music`, `-m` | 音乐文件，按视频长度循环并淡入淡出 | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--title` | 视频开头的文字 | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--progress` | 视频内的进度条，显示速度和剩余时间 | `satisfying`, `timelapse` |

**分辨率：** `360p`、`480p`、`720p`、`1080p`、`1440p`、`4k`、`shorts`（1080x1920）、`square`（1080x1080）和 `auto`；`auto` 跟随马赛克的尺寸，最高为 4K。

`mosavid --quiet <command>` 只显示错误，`mosavid --verbose <command>` 显示更多信息。

## 使用自己的图块

```bash
mosavid image -i photo.jpg -o mosaic.png --pool path/to/your/images
```

目录中需要有 `.jpg`、`.jpeg`、`.png` 或 `.webp` 文件。好的图块集应该：

- **颜色丰富。** 每个图块都按平均颜色选取。几百张从很暗到很亮的图片，再加上一些鲜艳的颜色，就能接近任何照片。
- **画面简单。** 在 10 到 30 像素下，只有轮廓鲜明的形状才能辨认。图块是从图片中心裁出的正方形，所以主体应位于中间。

自带的图块集由 [`scripts/build_pool.py`](../../scripts/build_pool.py) 生成。

## Python API

命令行只是一层薄薄的封装，底层的类可以直接使用：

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

图片是按 OpenCV 的 BGR 顺序排列的 NumPy 数组。内部模块在次要版本之间仍可能变化，如果基于它们开发，请固定版本。

## 工作原理

1. **加载图块。** 图块集中的每张图片都会裁成正方形并缩放到图块大小，同时保存其平均颜色。
2. **分割照片。** 照片会被分成边长为 `--stride` 像素的网格。边缘不足一整格的像素会被舍弃。
3. **匹配。** 每个格子选用平均颜色最接近的图块（欧氏距离）。
4. **制作动画。** 生成器随时间把图块放到空白画布上。拼贴过程的最后一帧与静态马赛克完全一致。
5. **编码。** 帧直接传给 ffmpeg，编码为 BT.709 色彩的 H.264。音乐和图块音效会一并混入，输出路径上只会出现完整的文件。

<details>
<summary><strong>项目结构</strong></summary>

```text
mosavid/
  cli.py         命令和选项
  media.py       用 ffmpeg 读取、编码和处理音频
  core/          图块加载、颜色匹配、马赛克、图片比例
  generators/    拼贴过程、延时和对比视频
  effects/       图块动画、转场、标题、进度条
  audio/         音乐和图块音效
  config/        预设、分辨率、默认值
  tiles/         自带的作品及其来源信息
scripts/         重新生成图块集和本页的图片
tests/           测试
```

</details>

### 速度

在 Apple M6 上使用 [1500x1000 示例](../../examples/great-wave.jpg)测得：

| 命令 | 时间 |
|---------|------|
| `image`，15,000 个图块 | 0.5 秒 |
| `quick-test`，8 秒视频 | 0.6 秒 |
| `timelapse --duration 15`，1080p | 3 秒 |
| `timelapse --duration 15`，4K | 12 秒 |
| `preset short`，60 秒视频 | 7 秒 |
| `video`，5 秒，1080p、30 fps | 21 秒 |

## 疑难解答

<details>
<summary><strong>视频太长</strong></summary>

`satisfying` 视频的时长等于图块数量除以 `--tiles-per-second`。请调大 `--stride` 或 `--tiles-per-second`，或改用时长固定的 `timelapse --duration` 或 `preset`。

</details>

<details>
<summary><strong>同一个图块反复出现</strong></summary>

像晴朗天空这样的均匀区域只有一种颜色，最接近的图块每次都相同。图块集中接近该颜色的图片越多，变化就越丰富。

</details>

<details>
<summary><strong>颜色看起来平淡或不对</strong></summary>

图块集中没有接近所缺颜色的图块。请添加颜色鲜艳的图片，或很暗、很亮的图片。

</details>

<details>
<summary><strong>马赛克难以辨认</strong></summary>

图块相对于图片太大。请减小 `--stride`，或换用更大的照片。根据经验，要认出一张脸，长边至少需要 80 个图块。

</details>

<details>
<summary><strong>"Unknown file type" 错误</strong></summary>

格式由输出路径决定。视频请使用 `.mp4`、`.mov`、`.m4v` 或 `.mkv`，图片请使用 `.png` 或 `.jpg`。

</details>

<details>
<summary><strong>标题缺字</strong></summary>

标题需要已安装且包含相应文字的字体。在 Linux 上可用 `apt install fonts-dejavu-core` 安装；中文、日文和韩文请用 `apt install fonts-noto-cjk`。Docker 镜像自带 DejaVu Sans。

</details>

还有其他问题？请[提交 issue](https://github.com/aliyilmazco/mosavid/issues/new/choose)。

## 参与贡献

欢迎提交错误报告、想法和 pull request。[CONTRIBUTING.md](../../CONTRIBUTING.md) 介绍了环境搭建和检查方法，[CHANGELOG.md](../../CHANGELOG.md) 列出了每个版本的变化。

## 图片来源

所有图片中的作品均属于公有领域。

- **图块：** 来自[芝加哥艺术博物馆](https://www.artic.edu/open-access/open-access-images)的 800 幅作品，以 [CC0](https://creativecommons.org/publicdomain/zero/1.0/) 发布，标题、作者和链接列在 [CREDITS.csv](../../mosavid/tiles/CREDITS.csv) 中
- **《神奈川冲浪里》**，葛饰北斋：[大都会艺术博物馆](https://www.metmuseum.org/art/collection/search/45434)，CC0
- **《蒙娜丽莎》**，列奥纳多·达·芬奇：[Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Mona_Lisa,_by_Leonardo_da_Vinci,_from_C2RMF_retouched.jpg)，公有领域

## 许可证

[MIT](../../LICENSE)
