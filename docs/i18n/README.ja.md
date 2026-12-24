<h1 align="center">mosavid</h1>

<p align="center">
  <strong>何百もの小さな美術作品で写真を組み立て直し、その過程を動画で楽しめます。</strong><br>
  フォトモザイク画像、組み立て動画、タイムラプス、ビフォーアフター動画、動画から作るモザイク動画のためのコマンドラインツールです。
</p>

<p align="center">
  <a href="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://pypi.org/project/mosavid/"><img alt="PyPI" src="https://img.shields.io/pypi/v/mosavid"></a>
  <img alt="Python 3.10～3.14" src="https://img.shields.io/badge/python-3.10%20to%203.14-blue">
  <img alt="Linux, macOS, Windows" src="https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey">
  <a href="../../LICENSE"><img alt="MIT ライセンス" src="https://img.shields.io/badge/license-MIT-green"></a>
</p>

<p align="center">
  <a href="../../README.md">English</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.pt-BR.md">Português (Brasil)</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <b>日本語</b> ·
  <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <img alt="葛飾北斎の「神奈川沖浪裏」が、小さな美術作品でらせん状に組み上がっていく様子" src="../gifs/satisfying.gif">
</p>

<p align="center">
  <a href="#インストール">インストール</a> ·
  <a href="#クイックスタート">クイックスタート</a> ·
  <a href="#コマンド">コマンド</a> ·
  <a href="#見た目の調整">見た目の調整</a> ·
  <a href="#自分のタイルを使う">自分のタイルを使う</a> ·
  <a href="#python-api">Python API</a> ·
  <a href="#仕組み">仕組み</a> ·
  <a href="#トラブルシューティング">トラブルシューティング</a>
</p>

## 特長

- **6 種類の出力：** モザイク画像、組み立て動画、タイムラプス、比較動画、プラットフォーム別プリセット、動画から作るモザイク動画
- **すぐに使える：** パブリックドメインの美術作品 800 点をタイルとして同梱しています。自分の画像も使えます
- **共有しやすい：** Shorts、Reels、TikTok、1080p、4K 向けの 8 種類のプリセットは、必ず長さの上限に収まります
- **見た目を自由に調整：** タイルのアニメーション 6 種類、配置順 6 種類、比較スタイル 5 種類、タイルの大きさは自由です
- **サウンド：** BGM は動画の長さに合わせてループし、フェードします。タイルを置くたびに控えめな音も鳴ります
- **ゆがまない：** 画像は動画の形に合わせて余白の追加、切り抜き、拡張を行い、引き伸ばしはしません
- **どこでも再生できる：** ブラウザー、スマートフォン、SNS で使える H.264 と AAC のファイルです
- **ほかのインストールは不要：** ffmpeg はパッケージに含まれています

## インストール

mosavid には Python 3.10 以降が必要です。Linux、macOS、Windows で動作します。

```bash
pip install mosavid
```

ほかのパッケージと分けて入れたい場合は、[pipx](https://pipx.pypa.io) を使います。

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

現在のディレクトリが `/work` としてマウントされるため、入力と出力のパスはそこからの相対パスになります。

</details>

<details>
<summary><strong>ソースから</strong></summary>

```bash
git clone https://github.com/aliyilmazco/mosavid.git
cd mosavid
pip install -e ".[dev]"
```

</details>

## クイックスタート

```bash
# まずはお試し：低解像度の 8 秒の動画を約 1 秒で作成
mosavid quick-test -i photo.jpg -o test.mp4

# モザイクだけを画像として作成
mosavid image -i photo.jpg -o mosaic.png

# タイルの音と好きな音楽を付けた、SNS 向けの縦長動画
mosavid preset -i photo.jpg --preset short --music song.mp3 -o short.mp4
```

手元に写真がない場合は、[`examples/`](../../examples) に「神奈川沖浪裏」と「モナ・リザ」があります。

## コマンド

| コマンド | 結果 |
|---------|--------|
| [`image`](#image) | PNG または JPEG のモザイク画像 |
| [`satisfying`](#satisfying) | タイルが 1 枚ずつ収まっていく動画 |
| [`timelapse`](#timelapse) | 指定した長さちょうどで完成する動画 |
| [`comparison`](#comparison) | 元の画像とモザイクを 1 本にまとめた動画 |
| [`preset`](#preset) | プラットフォーム向けの設定済みの動画 |
| [`video`](#video) | 動画のすべてのフレームをモザイクに変換 |
| `quick-test` | 画像とタイルを確かめるための小さなプレビュー |
| `list-options` | すべてのプリセット、解像度、アニメーション、配置順 |

`mosavid <command> --help` で、すべてのオプションと既定値を確認できます。`--output` を指定しない場合、結果は `data/` に保存されます。

### `image`

```bash
mosavid image -i photo.jpg -o mosaic.png --stride 10
```

![小さな美術作品で作った「神奈川沖浪裏」のモザイク](../gifs/image.png)

`--aspect-ratio 16:9`、`9:16`、`1:1` を指定すると、画像を別の比率に広げ、増えた部分をモザイクで埋めます。

### `satisfying`

```bash
mosavid satisfying -i photo.jpg -o build.mp4 \
  --stride 20 --tiles-per-second 200 --order spiral
```

| オプション | 説明 | 既定値 |
|--------|-------------|---------|
| `--tiles-per-second`, `-t` | 組み立ての速さ（`0.1`～`1000`） | `5` |
| `--animation`, `-a` | タイルの現れ方。[アニメーション](#アニメーション)を参照 | `drop_in` |
| `--order` | 次に置くタイルの決め方。[配置順](#配置順)を参照 | `row_by_row` |
| `--sound-effects` | タイルが収まるときに控えめな音を鳴らす | オフ |
| `--easing`, `--no-easing` | 始めと終わりをゆっくりにするか、一定の速さにするか | オン |
| `--fps` | 1 秒あたりのフレーム数（1～120） | `30` |

レンダリングを始める前に、予想される長さが表示されます。既定の速さはゆったりしています。1500x1000 の写真には 10 ピクセルのタイルが 15,000 枚あり、動画は 50 分になります。短くするには、タイルを大きくするか速さを上げてください。速さを[プリセット](#preset)に任せることもできます。

### `timelapse`

```bash
mosavid timelapse -i photo.jpg -o timelapse.mp4 \
  --duration 15 --adaptive --order diagonal
```

![モザイクが斜めに組み上がっていくタイムラプス](../gifs/timelapse.gif)

| オプション | 説明 | 既定値 |
|--------|-------------|---------|
| `--duration`, `-d` | 動画の長さ（秒） | `30` |
| `--order` | 次に置くタイルの決め方 | `row_by_row` |
| `--adaptive` | ゆっくり始まり、ゆっくり終わる。`--no-easing` を付けると加速だけになる | オフ |

### `comparison`

```bash
mosavid comparison -i photo.jpg -o comparison.mp4 --style slider
```

![元の画像とモザイクの間を動くスライダー](../gifs/comparison.gif)

| オプション | 説明 | 既定値 |
|--------|-------------|---------|
| `--style` | `wipe`、`fade`、`slide`、`slider`、`side_by_side` | `wipe` |
| `--hold-time` | それぞれの画像を表示する秒数 | `3` |
| `--transition-time` | 一方の画像からもう一方の画像へ切り替わるのにかかる秒数 | `2` |

### `preset`

```bash
mosavid preset -i photo.jpg -o reel.mp4 --preset instagram_reel
```

<img align="right" width="200" alt="「モナ・リザ」が中央から組み上がっていく縦長動画" src="../gifs/preset.gif">

| プリセット | 動画 | 長さ | アニメーション、配置順 |
|--------|-------|--------|------------------|
| `short` | 1080x1920 | 15～60 秒 | `pop`, `random` |
| `instagram_reel` | 1080x1920 | 15～90 秒 | `pop`, `center_out` |
| `tiktok` | 1080x1920 | 10～60 秒 | `slide_in`, `random` |
| `standard` | 1920x1080 | 1～3 分 | `drop_in`, `row_by_row` |
| `satisfying` | 1920x1080 | 3～10 分 | `fade_in`, `spiral` |
| `timelapse` | 1920x1080 | 30～60 秒 | `none`, `row_by_row` |
| `4k_showcase` | 3840x2160, 60 fps | 2～5 分 | `fade_in`, `row_by_row` |
| `quick_demo` | 1280x720 | 5～30 秒 | `none`, `row_by_row` |

速さはタイルの枚数に合わせて決まるため、動画は必ずこの長さに収まります。`timelapse` と `quick_demo` 以外のプリセットには、タイルの音が付きます。

<br clear="right">

### `video`

```bash
mosavid video -i clip.mp4 -o mosaic.mp4 --stride 12 --overlay-ratio 0.3
```

![隅に元の動画を表示した、動くモザイク](../gifs/video.gif)

入力した動画のフレームレートと音声は保たれます。`--overlay-ratio` を使うと、元の動画を隅に表示します。大きさは画面の半分までです。

## 見た目の調整

### タイルの大きさ

`--stride` は、タイルの大きさを入力画像のピクセル数で指定します。小さいタイルでは細部まで表現でき、大きいタイルでは一つひとつの作品が見えます。

![8、16、32 ピクセルのタイルで作った「モナ・リザ」の顔](../gifs/strides.png)

### アニメーション

![すべてのタイルアニメーションを並べたもの](../gifs/animations.gif)

`drop_in`、`fade_in`、`slide_in`、`pop`、`scale_up`、`rotate_in` を、大きいタイルとスローモーションで示しています。`none` では動きを付けずにタイルを置きます。

### 配置順

![すべての配置順を並べたもの](../gifs/orders.gif)

`row_by_row`、`column_by_column`、`random`、`spiral`、`center_out`、`diagonal` があります。

### 動画の形

横長の写真では縦長の動画が埋まりません。どう処理するかは `--fit` で決めます。

![縦長動画に入れた横長の画像：余白付き、切り抜き、拡張](../gifs/fit.png)

| 値 | 効果 |
|-------|--------|
| `pad` | 暗い帯の間に画像全体を表示します。プリセット以外の既定値です |
| `crop` | 画像の中央部分で画面を埋めます。プリセットの既定値です |
| `extend` | 画像全体を表示し、その端をモザイクとして延長します |

### 共通オプション

| オプション | 説明 | 使えるコマンド |
|--------|-------------|--------------|
| `--input`, `-i` | 入力する画像または動画 | すべて |
| `--output`, `-o` | 出力先のパス。動画は `.mp4`、`.mov`、`.m4v`、`.mkv`、画像は `.png`、`.jpg` | すべて |
| `--pool`, `-p` | 自分のタイルを入れたディレクトリ | すべて |
| `--stride`, `-s` | タイルの大きさ（ピクセル）、1～500（既定値は `10`） | `preset` と `quick-test` 以外のすべて |
| `--resolution`, `-r` | 動画のサイズ | `satisfying`, `timelapse`, `comparison` |
| `--fit` | [動画の形](#動画の形)を参照 | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--music`, `-m` | 音楽ファイル。動画の長さに合わせてループし、フェードイン、フェードアウトする | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--title` | 動画の冒頭に表示する文字 | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--progress` | 速さと残り時間を示す進行状況バーを動画内に表示 | `satisfying`, `timelapse` |

**解像度：** `360p`、`480p`、`720p`、`1080p`、`1440p`、`4k`、`shorts`（1080x1920）、`square`（1080x1080）、`auto` があります。`auto` はモザイクのサイズに合わせ、4K を上限とします。

`mosavid --quiet <command>` はエラーだけを、`mosavid --verbose <command>` はより詳しい情報を表示します。

## 自分のタイルを使う

```bash
mosavid image -i photo.jpg -o mosaic.png --pool path/to/your/images
```

ディレクトリには `.jpg`、`.jpeg`、`.png`、`.webp` のいずれかのファイルが必要です。よいコレクションの条件は次のとおりです。

- **色が豊富。** タイルは平均色で選ばれます。とても暗い画像からとても明るい画像まで数百枚あり、鮮やかな色も含まれていれば、どんな写真にも近づけます。
- **シンプルな画像。** 10～30 ピクセルでは、はっきりした形しか見分けられません。タイルは画像の中央から正方形に切り抜くため、主役は中央に置いてください。

同梱のコレクションは [`scripts/build_pool.py`](../../scripts/build_pool.py) で作成しました。

## Python API

コマンドラインは、直接使えるクラスを薄く包んだものです。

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

画像は、OpenCV の BGR 順の NumPy 配列です。内部モジュールはマイナーバージョン間で変わる可能性があるため、これらを使って開発する場合はバージョンを固定してください。

## 仕組み

1. **タイルを読み込む。** コレクションの各画像を正方形に切り抜いてタイルの大きさに縮小し、平均色を記録します。
2. **写真を分割する。** 写真を `--stride` ピクセルのマス目に分けます。1 マスに満たない端のピクセルは切り捨てます。
3. **色を合わせる。** 各マスに、平均色が最も近いタイルを割り当てます（ユークリッド距離）。
4. **動きを付ける。** 何もないキャンバスに、時間とともにタイルを置いていきます。組み立ての最後のフレームは、静止画のモザイクと完全に一致します。
5. **エンコードする。** フレームをそのまま ffmpeg に渡し、BT.709 の色の H.264 にします。音楽とタイルの音も合成し、出力先には完成したファイルだけが現れます。

<details>
<summary><strong>プロジェクトの構成</strong></summary>

```text
mosavid/
  cli.py         コマンドとオプション
  media.py       ffmpeg による読み込み、エンコード、音声
  core/          タイルの読み込み、色合わせ、モザイク、画像の形
  generators/    組み立て動画、タイムラプス、比較動画
  effects/       タイルのアニメーション、切り替え効果、タイトル、進行状況バー
  audio/         音楽とタイルの音
  config/        プリセット、解像度、既定値
  tiles/         同梱の作品とその出典
scripts/         タイルのコレクションとこのページの画像を再生成
tests/           テスト
```

</details>

### 処理速度

Apple M6 で [1500x1000 のサンプル](../../examples/great-wave.jpg)を使って計測しました。

| コマンド | 時間 |
|---------|------|
| `image`、タイル 15,000 枚 | 0.5 秒 |
| `quick-test`、8 秒の動画 | 0.6 秒 |
| `timelapse --duration 15`、1080p | 3 秒 |
| `timelapse --duration 15`、4K | 12 秒 |
| `preset short`、60 秒の動画 | 7 秒 |
| `video`、5 秒、1080p、30 fps | 21 秒 |

## トラブルシューティング

<details>
<summary><strong>動画が長すぎる</strong></summary>

`satisfying` の動画の長さは、タイルの枚数を `--tiles-per-second` で割った値です。`--stride` か `--tiles-per-second` を大きくするか、長さが決まっている `timelapse --duration` や `preset` を使ってください。

</details>

<details>
<summary><strong>同じタイルが何度も現れる</strong></summary>

晴れた空のような均一な部分は 1 色なので、最も近いタイルが毎回同じになります。その色に近い画像をコレクションに増やすと、変化が出ます。

</details>

<details>
<summary><strong>色がくすんでいる、または違って見える</strong></summary>

足りない色に近いタイルがコレクションにありません。鮮やかな色の画像や、とても暗い画像、とても明るい画像を追加してください。

</details>

<details>
<summary><strong>何のモザイクか分かりにくい</strong></summary>

画像に対してタイルが大きすぎます。`--stride` を小さくするか、もっと大きい写真を使ってください。目安として、顔を見分けるには長辺に 80 枚以上のタイルが必要です。

</details>

<details>
<summary><strong>「Unknown file type」エラー</strong></summary>

形式は出力先のパスで決まります。動画には `.mp4`、`.mov`、`.m4v`、`.mkv`、画像には `.png`、`.jpg` を使ってください。

</details>

<details>
<summary><strong>タイトルの文字が欠ける</strong></summary>

タイトルには、その文字を含むフォントがインストールされている必要があります。Linux では `apt install fonts-dejavu-core` で、中国語、日本語、韓国語の場合は `apt install fonts-noto-cjk` でインストールできます。Docker イメージには DejaVu Sans が入っています。

</details>

ほかに問題があれば、[issue を作成](https://github.com/aliyilmazco/mosavid/issues/new/choose)してください。

## 貢献するには

バグ報告、アイデア、プルリクエストを歓迎します。準備とチェックの方法は [CONTRIBUTING.md](../../CONTRIBUTING.md)、各バージョンの変更点は [CHANGELOG.md](../../CHANGELOG.md) をご覧ください。

## 画像の出典

画像の作品はすべてパブリックドメインです。

- **タイル：** [シカゴ美術館](https://www.artic.edu/open-access/open-access-images)の 800 作品。[CC0](https://creativecommons.org/publicdomain/zero/1.0/) で公開されたもので、作品名、作者、リンクは [CREDITS.csv](../../mosavid/tiles/CREDITS.csv) に記載しています
- **「神奈川沖浪裏」** 葛飾北斎：[メトロポリタン美術館](https://www.metmuseum.org/art/collection/search/45434)、CC0
- **「モナ・リザ」** レオナルド・ダ・ヴィンチ：[Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Mona_Lisa,_by_Leonardo_da_Vinci,_from_C2RMF_retouched.jpg)、パブリックドメイン

## ライセンス

[MIT](../../LICENSE)
