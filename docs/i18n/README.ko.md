<h1 align="center">mosavid</h1>

<p align="center">
  <strong>작은 미술 작품 수백 점으로 사진을 다시 만들고, 그 과정을 영상으로 감상하세요.</strong><br>
  포토모자이크 이미지, 제작 과정 영상, 타임랩스, 전후 비교 클립, 영상으로 만드는 모자이크 영상을 위한 명령줄 도구입니다.
</p>

<p align="center">
  <a href="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://pypi.org/project/mosavid/"><img alt="PyPI" src="https://img.shields.io/pypi/v/mosavid"></a>
  <img alt="Python 3.10~3.14" src="https://img.shields.io/badge/python-3.10%20to%203.14-blue">
  <img alt="Linux, macOS, Windows" src="https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey">
  <a href="../../LICENSE"><img alt="MIT 라이선스" src="https://img.shields.io/badge/license-MIT-green"></a>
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
  <a href="README.ja.md">日本語</a> ·
  <b>한국어</b>
</p>

<p align="center">
  <img alt="호쿠사이의 '가나가와 해변의 높은 파도 아래'가 작은 미술 작품들로 나선형을 따라 다시 만들어지는 모습" src="../gifs/satisfying.gif">
</p>

<p align="center">
  <a href="#설치">설치</a> ·
  <a href="#빠른-시작">빠른 시작</a> ·
  <a href="#명령어">명령어</a> ·
  <a href="#모양-꾸미기">모양 꾸미기</a> ·
  <a href="#나만의-타일">나만의 타일</a> ·
  <a href="#python-api">Python API</a> ·
  <a href="#작동-방식">작동 방식</a> ·
  <a href="#문제-해결">문제 해결</a>
</p>

## 특징

- **여섯 가지 결과물:** 모자이크 이미지, 제작 과정 영상, 타임랩스, 비교 영상, 플랫폼별 프리셋, 영상으로 만드는 모자이크 영상
- **바로 사용 가능:** 퍼블릭 도메인 미술 작품 800점이 타일로 들어 있으며, 직접 준비한 이미지도 쓸 수 있습니다
- **공유에 알맞게:** Shorts, Reels, TikTok, 1080p, 4K용 프리셋 8개는 항상 길이 제한을 지킵니다
- **원하는 모양으로:** 타일 애니메이션 6가지, 배치 순서 6가지, 비교 스타일 5가지, 자유로운 타일 크기
- **소리:** 영상 길이에 맞춰 반복되고 페이드되는 배경 음악과, 타일이 놓일 때마다 나는 부드러운 소리
- **왜곡 없음:** 이미지는 영상 비율에 맞춰 여백을 넣거나, 자르거나, 확장할 뿐 늘리지 않습니다
- **어디서나 재생:** 브라우저, 휴대폰, 소셜 앱에서 쓸 수 있는 H.264 및 AAC 파일
- **추가 설치 불필요:** ffmpeg가 패키지에 포함되어 있습니다

## 설치

mosavid는 Python 3.10 이상이 필요하며 Linux, macOS, Windows에서 실행됩니다.

```bash
pip install mosavid
```

다른 패키지와 분리해서 설치하려면 [pipx](https://pipx.pypa.io)를 사용하세요.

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

현재 디렉터리가 `/work`로 마운트되므로 입력 및 출력 경로는 이 디렉터리를 기준으로 합니다.

</details>

<details>
<summary><strong>소스에서 설치</strong></summary>

```bash
git clone https://github.com/aliyilmazco/mosavid.git
cd mosavid
pip install -e ".[dev]"
```

</details>

## 빠른 시작

```bash
# 먼저 맛보기: 약 1초 만에 만들어지는 8초짜리 저해상도 영상
mosavid quick-test -i photo.jpg -o test.mp4

# 모자이크만 이미지로 저장
mosavid image -i photo.jpg -o mosaic.png

# 타일 소리와 원하는 음악을 넣은 소셜 미디어용 세로 영상
mosavid preset -i photo.jpg --preset short --music song.mp3 -o short.mp4
```

가지고 있는 사진이 없나요? [`examples/`](../../examples)에 '가나가와 해변의 높은 파도 아래'와 '모나리자'가 있습니다.

## 명령어

| 명령어 | 결과 |
|---------|--------|
| [`image`](#image) | PNG 또는 JPEG 모자이크 이미지 |
| [`satisfying`](#satisfying) | 타일이 하나씩 제자리에 놓이는 영상 |
| [`timelapse`](#timelapse) | 지정한 길이에 정확히 맞춰 완성되는 영상 |
| [`comparison`](#comparison) | 원본과 모자이크를 한 영상에 담기 |
| [`preset`](#preset) | 플랫폼에 맞게 미리 준비된 설정 |
| [`video`](#video) | 영상의 모든 프레임을 모자이크로 변환 |
| `quick-test` | 이미지와 타일을 확인하기 위한 작은 미리보기 |
| `list-options` | 모든 프리셋, 해상도, 애니메이션, 배치 순서 |

`mosavid <command> --help`는 모든 옵션과 기본값을 보여 줍니다. `--output`을 지정하지 않으면 결과는 `data/`에 저장됩니다.

### `image`

```bash
mosavid image -i photo.jpg -o mosaic.png --stride 10
```

![작은 미술 작품들로 만든 '가나가와 해변의 높은 파도 아래' 모자이크](../gifs/image.png)

`--aspect-ratio 16:9`, `9:16` 또는 `1:1`은 이미지를 다른 비율로 확장하고 새로 생긴 영역을 모자이크로 채웁니다.

### `satisfying`

```bash
mosavid satisfying -i photo.jpg -o build.mp4 \
  --stride 20 --tiles-per-second 200 --order spiral
```

| 옵션 | 설명 | 기본값 |
|--------|-------------|---------|
| `--tiles-per-second`, `-t` | 제작 속도(`0.1`~`1000`) | `5` |
| `--animation`, `-a` | 타일이 나타나는 방식, [애니메이션](#애니메이션) 참고 | `drop_in` |
| `--order` | 다음에 놓일 타일을 정하는 방식, [배치 순서](#배치-순서) 참고 | `row_by_row` |
| `--sound-effects` | 타일이 놓일 때 부드러운 소리 재생 | 끔 |
| `--easing`, `--no-easing` | 시작과 끝을 느리게 하거나 일정한 속도 유지 | 켬 |
| `--fps` | 초당 프레임 수(1~120) | `30` |

렌더링을 시작하기 전에 예상 길이가 표시됩니다. 기본 속도는 느긋한 편입니다. 1500x1000 사진에는 10픽셀 타일이 15,000개 들어가므로 영상이 50분이 됩니다. 더 짧게 만들려면 타일을 키우거나 속도를 높이세요. 속도를 [프리셋](#preset)에 맡겨도 됩니다.

### `timelapse`

```bash
mosavid timelapse -i photo.jpg -o timelapse.mp4 \
  --duration 15 --adaptive --order diagonal
```

![모자이크가 대각선으로 만들어지는 타임랩스](../gifs/timelapse.gif)

| 옵션 | 설명 | 기본값 |
|--------|-------------|---------|
| `--duration`, `-d` | 영상 길이(초) | `30` |
| `--order` | 다음에 놓일 타일을 정하는 방식 | `row_by_row` |
| `--adaptive` | 천천히 시작해서 천천히 끝남. `--no-easing`을 쓰면 점점 빨라지기만 함 | 끔 |

### `comparison`

```bash
mosavid comparison -i photo.jpg -o comparison.mp4 --style slider
```

![원본 이미지와 모자이크 사이를 움직이는 슬라이더](../gifs/comparison.gif)

| 옵션 | 설명 | 기본값 |
|--------|-------------|---------|
| `--style` | `wipe`, `fade`, `slide`, `slider` 또는 `side_by_side` | `wipe` |
| `--hold-time` | 각 이미지를 보여 주는 시간(초) | `3` |
| `--transition-time` | 한 이미지에서 다른 이미지로 넘어가는 시간(초) | `2` |

### `preset`

```bash
mosavid preset -i photo.jpg -o reel.mp4 --preset instagram_reel
```

<img align="right" width="200" alt="'모나리자'가 가운데부터 만들어지는 세로 영상" src="../gifs/preset.gif">

| 프리셋 | 영상 | 길이 | 애니메이션, 배치 순서 |
|--------|-------|--------|------------------|
| `short` | 1080x1920 | 15~60초 | `pop`, `random` |
| `instagram_reel` | 1080x1920 | 15~90초 | `pop`, `center_out` |
| `tiktok` | 1080x1920 | 10~60초 | `slide_in`, `random` |
| `standard` | 1920x1080 | 1~3분 | `drop_in`, `row_by_row` |
| `satisfying` | 1920x1080 | 3~10분 | `fade_in`, `spiral` |
| `timelapse` | 1920x1080 | 30~60초 | `none`, `row_by_row` |
| `4k_showcase` | 3840x2160, 60 fps | 2~5분 | `fade_in`, `row_by_row` |
| `quick_demo` | 1280x720 | 5~30초 | `none`, `row_by_row` |

속도가 타일 수에 맞춰 조절되므로 영상은 항상 이 길이 안에 들어옵니다. `timelapse`와 `quick_demo`를 제외한 모든 프리셋에는 타일 소리가 있습니다.

<br clear="right">

### `video`

```bash
mosavid video -i clip.mp4 -o mosaic.mp4 --stride 12 --overlay-ratio 0.3
```

![모서리에 원본 영상이 보이는 움직이는 모자이크](../gifs/video.gif)

입력 영상의 프레임 속도와 소리는 그대로 유지됩니다. `--overlay-ratio`는 원본을 모서리에 보여 주며, 크기는 최대 화면의 절반입니다.

## 모양 꾸미기

### 타일 크기

`--stride`는 입력 이미지의 픽셀을 기준으로 한 타일 크기입니다. 작은 타일은 세부 묘사가 살아나고, 큰 타일은 작품 하나하나가 보입니다.

![8, 16, 32픽셀 타일로 만든 '모나리자'의 얼굴](../gifs/strides.png)

### 애니메이션

![모든 타일 애니메이션을 나란히 놓은 모습](../gifs/animations.gif)

`drop_in`, `fade_in`, `slide_in`, `pop`, `scale_up`, `rotate_in`을 큰 타일과 슬로 모션으로 보여 줍니다. `none`은 움직임 없이 타일을 놓습니다.

### 배치 순서

![모든 배치 순서를 나란히 놓은 모습](../gifs/orders.gif)

`row_by_row`, `column_by_column`, `random`, `spiral`, `center_out`, `diagonal`이 있습니다.

### 영상 비율

가로 사진은 세로 영상을 가득 채우지 못합니다. 어떻게 처리할지는 `--fit`으로 정합니다.

![세로 영상에 넣은 가로 이미지: 여백 추가, 자르기, 확장](../gifs/fit.png)

| 값 | 효과 |
|-------|--------|
| `pad` | 어두운 여백 사이에 이미지 전체를 보여 줍니다. 프리셋을 쓰지 않을 때의 기본값입니다 |
| `crop` | 이미지의 가운데 부분으로 화면을 채웁니다. 프리셋의 기본값입니다 |
| `extend` | 이미지 전체를 보여 주고 가장자리를 모자이크로 이어 갑니다 |

### 공통 옵션

| 옵션 | 설명 | 사용 가능한 명령어 |
|--------|-------------|--------------|
| `--input`, `-i` | 입력 이미지 또는 영상 | 모두 |
| `--output`, `-o` | 출력 경로: 영상은 `.mp4`, `.mov`, `.m4v` 또는 `.mkv`, 이미지는 `.png` 또는 `.jpg` | 모두 |
| `--pool`, `-p` | 나만의 타일이 있는 디렉터리 | 모두 |
| `--stride`, `-s` | 타일 크기(픽셀), 1~500(기본값 `10`) | `preset`과 `quick-test`를 제외한 모두 |
| `--resolution`, `-r` | 영상 크기 | `satisfying`, `timelapse`, `comparison` |
| `--fit` | [영상 비율](#영상-비율) 참고 | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--music`, `-m` | 음악 파일. 영상 길이에 맞춰 반복되고 처음과 끝이 페이드됨 | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--title` | 영상 시작 부분에 나오는 글자 | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--progress` | 속도와 남은 시간을 보여 주는 영상 속 진행률 표시줄 | `satisfying`, `timelapse` |

**해상도:** `360p`, `480p`, `720p`, `1080p`, `1440p`, `4k`, `shorts`(1080x1920), `square`(1080x1080), `auto`가 있습니다. `auto`는 모자이크 크기를 따르며 최대 4K입니다.

`mosavid --quiet <command>`는 오류만, `mosavid --verbose <command>`는 더 자세한 정보를 표시합니다.

## 나만의 타일

```bash
mosavid image -i photo.jpg -o mosaic.png --pool path/to/your/images
```

디렉터리에는 `.jpg`, `.jpeg`, `.png` 또는 `.webp` 파일이 있어야 합니다. 좋은 모음의 조건은 다음과 같습니다.

- **다양한 색.** 타일은 평균 색을 기준으로 선택됩니다. 아주 어두운 것부터 아주 밝은 것까지 이미지 수백 장에 선명한 색이 조금 섞여 있으면 어떤 사진이든 비슷하게 만들 수 있습니다.
- **단순한 이미지.** 10~30픽셀에서는 뚜렷한 형태만 알아볼 수 있습니다. 타일은 가운데를 정사각형으로 잘라 만들기 때문에 주요 대상이 가운데에 있어야 합니다.

기본 모음은 [`scripts/build_pool.py`](../../scripts/build_pool.py)로 만들었습니다.

## Python API

명령줄은 직접 사용할 수 있는 클래스를 얇게 감싼 것입니다.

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

이미지는 OpenCV의 BGR 순서로 된 NumPy 배열입니다. 내부 모듈은 마이너 버전 사이에도 바뀔 수 있으므로, 이를 바탕으로 개발한다면 버전을 고정하세요.

## 작동 방식

1. **타일 불러오기.** 모음의 각 이미지를 정사각형으로 자르고 타일 크기로 맞춘 뒤 평균 색을 저장합니다.
2. **사진 나누기.** 사진을 `--stride`픽셀 크기의 칸으로 나눕니다. 한 칸을 다 채우지 못하는 가장자리 픽셀은 버립니다.
3. **색 맞추기.** 각 칸에 평균 색이 가장 가까운 타일을 배정합니다(유클리드 거리).
4. **움직임 만들기.** 빈 캔버스에 시간 순서대로 타일을 놓습니다. 제작 과정의 마지막 프레임은 정지 모자이크와 정확히 같습니다.
5. **인코딩.** 프레임을 바로 ffmpeg로 보내 BT.709 색상의 H.264로 만듭니다. 음악과 타일 소리도 함께 섞으며, 출력 경로에는 완성된 파일만 나타납니다.

<details>
<summary><strong>프로젝트 구조</strong></summary>

```text
mosavid/
  cli.py         명령어와 옵션
  media.py       ffmpeg를 이용한 읽기, 인코딩, 오디오
  core/          타일 불러오기, 색 맞추기, 모자이크, 이미지 비율
  generators/    제작 과정, 타임랩스, 비교 영상
  effects/       타일 애니메이션, 전환 효과, 제목, 진행률 표시줄
  audio/         음악과 타일 소리
  config/        프리셋, 해상도, 기본값
  tiles/         기본 제공 작품과 출처
scripts/         타일 모음과 이 페이지의 이미지를 다시 생성
tests/           테스트
```

</details>

### 속도

Apple M6에서 [1500x1000 예제](../../examples/great-wave.jpg)로 측정했습니다.

| 명령어 | 시간 |
|---------|------|
| `image`, 타일 15,000개 | 0.5초 |
| `quick-test`, 8초 영상 | 0.6초 |
| `timelapse --duration 15`, 1080p | 3초 |
| `timelapse --duration 15`, 4K | 12초 |
| `preset short`, 60초 영상 | 7초 |
| `video`, 5초, 1080p, 30fps | 21초 |

## 문제 해결

<details>
<summary><strong>영상이 너무 깁니다</strong></summary>

`satisfying` 영상의 길이는 타일 수를 `--tiles-per-second`로 나눈 값입니다. `--stride`나 `--tiles-per-second`를 높이거나, 길이가 고정된 `timelapse --duration` 또는 `preset`을 사용하세요.

</details>

<details>
<summary><strong>같은 타일이 계속 반복됩니다</strong></summary>

맑은 하늘처럼 균일한 부분은 색이 하나라서 가장 가까운 타일이 매번 같습니다. 그 색에 가까운 이미지를 타일 모음에 더 넣으면 다양해집니다.

</details>

<details>
<summary><strong>색이 밋밋하거나 이상해 보입니다</strong></summary>

타일 모음에 부족한 색과 가까운 타일이 없습니다. 선명한 색의 이미지나 아주 어둡거나 아주 밝은 이미지를 추가하세요.

</details>

<details>
<summary><strong>모자이크를 알아보기 어렵습니다</strong></summary>

이미지에 비해 타일이 너무 큽니다. `--stride`를 낮추거나 더 큰 사진을 사용하세요. 대체로 얼굴을 알아보려면 긴 쪽에 타일이 80개 이상 필요합니다.

</details>

<details>
<summary><strong>"Unknown file type" 오류</strong></summary>

형식은 출력 경로로 정해집니다. 영상은 `.mp4`, `.mov`, `.m4v` 또는 `.mkv`, 이미지는 `.png` 또는 `.jpg`를 사용하세요.

</details>

<details>
<summary><strong>제목의 글자가 빠집니다</strong></summary>

제목에 쓰인 글자가 들어 있는 글꼴이 설치되어 있어야 합니다. Linux에서는 `apt install fonts-dejavu-core`로, 중국어, 일본어, 한국어는 `apt install fonts-noto-cjk`로 설치하세요. Docker 이미지에는 DejaVu Sans가 있습니다.

</details>

다른 문제가 있나요? [이슈를 등록해 주세요](https://github.com/aliyilmazco/mosavid/issues/new/choose).

## 기여하기

버그 신고, 아이디어, 풀 리퀘스트를 환영합니다. [CONTRIBUTING.md](../../CONTRIBUTING.md)는 준비와 검사 방법을, [CHANGELOG.md](../../CHANGELOG.md)는 버전별 변경 사항을 설명합니다.

## 이미지 출처

모든 이미지의 작품은 퍼블릭 도메인입니다.

- **타일:** [시카고 미술관](https://www.artic.edu/open-access/open-access-images)의 작품 800점. [CC0](https://creativecommons.org/publicdomain/zero/1.0/)로 공개되었으며 제목, 작가, 링크는 [CREDITS.csv](../../mosavid/tiles/CREDITS.csv)에 있습니다
- **가나가와 해변의 높은 파도 아래**, 가쓰시카 호쿠사이: [메트로폴리탄 미술관](https://www.metmuseum.org/art/collection/search/45434), CC0
- **모나리자**, 레오나르도 다빈치: [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Mona_Lisa,_by_Leonardo_da_Vinci,_from_C2RMF_retouched.jpg), 퍼블릭 도메인

## 라이선스

[MIT](../../LICENSE)
