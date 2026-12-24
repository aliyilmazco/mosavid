<h1 align="center">mosavid</h1>

<p align="center">
  <strong>Соберите фото из сотен маленьких произведений искусства и посмотрите на видео, как оно складывается.</strong><br>
  Инструмент командной строки для фотомозаик, видео сборки, таймлапсов, роликов «до и после» и превращения видео в мозаику.
</p>

<p align="center">
  <a href="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://pypi.org/project/mosavid/"><img alt="PyPI" src="https://img.shields.io/pypi/v/mosavid"></a>
  <img alt="Python 3.10–3.14" src="https://img.shields.io/badge/python-3.10%20to%203.14-blue">
  <img alt="Linux, macOS, Windows" src="https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey">
  <a href="../../LICENSE"><img alt="Лицензия MIT" src="https://img.shields.io/badge/license-MIT-green"></a>
</p>

<p align="center">
  <a href="../../README.md">English</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.pt-BR.md">Português (Brasil)</a> ·
  <b>Русский</b> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <img alt="«Большая волна» Хокусая собирается по спирали из маленьких произведений искусства" src="../gifs/satisfying.gif">
</p>

<p align="center">
  <a href="#установка">Установка</a> ·
  <a href="#быстрый-старт">Быстрый старт</a> ·
  <a href="#команды">Команды</a> ·
  <a href="#оформление">Оформление</a> ·
  <a href="#свои-плитки">Свои плитки</a> ·
  <a href="#python-api">Python API</a> ·
  <a href="#как-это-работает">Как это работает</a> ·
  <a href="#решение-проблем">Решение проблем</a>
</p>

## Возможности

- **Шесть видов результата:** мозаичные изображения, видео сборки, таймлапсы, сравнения, пресеты для платформ и видео, превращённые в мозаику
- **Готово к работе:** в комплекте 800 произведений искусства из общественного достояния, но можно взять и свои изображения
- **Для публикации:** восемь пресетов для Shorts, Reels, TikTok, 1080p и 4K, которые всегда укладываются в свой лимит длительности
- **Гибкая настройка вида:** 6 анимаций плиток, 6 вариантов порядка укладки, 5 стилей сравнения, любой размер плитки
- **Звук:** фоновая музыка, которая повторяется по длине видео и плавно начинается и затихает, и тихий звук для каждой уложенной плитки
- **Без искажений:** изображения дополняются полями, обрезаются или расширяются под форму видео, но не растягиваются
- **Воспроизводится везде:** файлы H.264 и AAC для браузеров, телефонов и соцсетей
- **Больше ничего не нужно ставить:** ffmpeg входит в пакет

## Установка

Для mosavid нужен Python 3.10 или новее; программа работает в Linux, macOS и Windows.

```bash
pip install mosavid
```

Чтобы держать её отдельно от других пакетов, используйте [pipx](https://pipx.pypa.io):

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

Текущий каталог монтируется как `/work`, поэтому пути к входным и выходным файлам указываются относительно него.

</details>

<details>
<summary><strong>Из исходного кода</strong></summary>

```bash
git clone https://github.com/aliyilmazco/mosavid.git
cd mosavid
pip install -e ".[dev]"
```

</details>

## Быстрый старт

```bash
# Для пробы: 8 секунд видео в низком разрешении, готово примерно за секунду
mosavid quick-test -i photo.jpg -o test.mp4

# Только мозаика, в виде изображения
mosavid image -i photo.jpg -o mosaic.png

# Вертикальное видео для соцсетей, со звуками плиток и своей музыкой
mosavid preset -i photo.jpg --preset short --music song.mp3 -o short.mp4
```

Нет фото под рукой? «Большая волна» и «Мона Лиза» лежат в [`examples/`](../../examples).

## Команды

| Команда | Результат |
|---------|--------|
| [`image`](#image) | Мозаика в PNG или JPEG |
| [`satisfying`](#satisfying) | Плитки одна за другой встают на место |
| [`timelapse`](#timelapse) | Сборка, которая длится ровно столько, сколько вы укажете |
| [`comparison`](#comparison) | Оригинал и мозаика в одном видео |
| [`preset`](#preset) | Готовые настройки для платформы |
| [`video`](#video) | Каждый кадр видео становится мозаикой |
| `quick-test` | Небольшой предпросмотр, чтобы проверить изображение и плитки |
| `list-options` | Все пресеты, разрешения, анимации и варианты порядка укладки |

`mosavid <command> --help` показывает все параметры и их значения по умолчанию. Результаты сохраняются в `data/`, если не указан `--output`.

### `image`

```bash
mosavid image -i photo.jpg -o mosaic.png --stride 10
```

![Мозаика «Большой волны» из маленьких произведений искусства](../gifs/image.png)

`--aspect-ratio 16:9`, `9:16` или `1:1` расширяет изображение до другой формы и заполняет новую область мозаикой.

### `satisfying`

```bash
mosavid satisfying -i photo.jpg -o build.mp4 \
  --stride 20 --tiles-per-second 200 --order spiral
```

| Параметр | Описание | По умолчанию |
|--------|-------------|---------|
| `--tiles-per-second`, `-t` | Скорость сборки (от `0.1` до `1000`) | `5` |
| `--animation`, `-a` | Как появляется плитка, см. [Анимации](#анимации) | `drop_in` |
| `--order` | Какая плитка следующая, см. [Порядок укладки](#порядок-укладки) | `row_by_row` |
| `--sound-effects` | Тихий звук, когда плитки встают на место | выкл. |
| `--easing`, `--no-easing` | Медленное начало и конец или постоянная скорость | вкл. |
| `--fps` | Кадров в секунду (от 1 до 120) | `30` |

Ожидаемая длительность выводится до начала рендеринга. Скорость по умолчанию неторопливая: в фото 1500x1000 помещается 15 000 плиток по 10 пикселей, это 50 минут видео. Чтобы видео было короче, возьмите плитки крупнее или скорость выше либо доверьте выбор скорости [пресету](#preset).

### `timelapse`

```bash
mosavid timelapse -i photo.jpg -o timelapse.mp4 \
  --duration 15 --adaptive --order diagonal
```

![Таймлапс мозаики, которая собирается по диагонали](../gifs/timelapse.gif)

| Параметр | Описание | По умолчанию |
|--------|-------------|---------|
| `--duration`, `-d` | Длительность видео в секундах | `30` |
| `--order` | Какая плитка следующая | `row_by_row` |
| `--adaptive` | Медленно начинается и заканчивается; с `--no-easing` только ускоряется | выкл. |

### `comparison`

```bash
mosavid comparison -i photo.jpg -o comparison.mp4 --style slider
```

![Ползунок движется между оригиналом и мозаикой](../gifs/comparison.gif)

| Параметр | Описание | По умолчанию |
|--------|-------------|---------|
| `--style` | `wipe`, `fade`, `slide`, `slider` или `side_by_side` | `wipe` |
| `--hold-time` | Сколько секунд показывается каждое изображение | `3` |
| `--transition-time` | Сколько секунд длится переход между изображениями | `2` |

### `preset`

```bash
mosavid preset -i photo.jpg -o reel.mp4 --preset instagram_reel
```

<img align="right" width="200" alt="Вертикальное видео: «Мона Лиза» собирается от центра" src="../gifs/preset.gif">

| Пресет | Видео | Длительность | Анимация, порядок |
|--------|-------|--------|------------------|
| `short` | 1080x1920 | 15–60 с | `pop`, `random` |
| `instagram_reel` | 1080x1920 | 15–90 с | `pop`, `center_out` |
| `tiktok` | 1080x1920 | 10–60 с | `slide_in`, `random` |
| `standard` | 1920x1080 | 1–3 мин | `drop_in`, `row_by_row` |
| `satisfying` | 1920x1080 | 3–10 мин | `fade_in`, `spiral` |
| `timelapse` | 1920x1080 | 30–60 с | `none`, `row_by_row` |
| `4k_showcase` | 3840x2160, 60 fps | 2–5 мин | `fade_in`, `row_by_row` |
| `quick_demo` | 1280x720 | 5–30 с | `none`, `row_by_row` |

Скорость подстраивается под число плиток, поэтому видео всегда укладывается в эту длительность. Во всех пресетах, кроме `timelapse` и `quick_demo`, есть звуки плиток.

<br clear="right">

### `video`

```bash
mosavid video -i clip.mp4 -o mosaic.mp4 --stride 12 --overlay-ratio 0.3
```

![Движущаяся мозаика с исходным видео в углу](../gifs/video.gif)

Частота кадров и звук исходного видео сохраняются. `--overlay-ratio` показывает оригинал в углу, не больше половины размера кадра.

## Оформление

### Размер плитки

`--stride` задаёт размер плитки в пикселях исходного изображения. Мелкие плитки передают больше деталей, а на крупных видны отдельные произведения.

![Лицо «Моны Лизы» с плитками 8, 16 и 32 пикселя](../gifs/strides.png)

### Анимации

![Все анимации плиток рядом](../gifs/animations.gif)

`drop_in`, `fade_in`, `slide_in`, `pop`, `scale_up` и `rotate_in`, здесь с крупными плитками и в замедленном темпе. `none` укладывает плитки без движения.

### Порядок укладки

![Все варианты порядка укладки рядом](../gifs/orders.gif)

`row_by_row`, `column_by_column`, `random`, `spiral`, `center_out` и `diagonal`.

### Форма видео

Горизонтальное фото не заполняет вертикальное видео. Что с ним делать, решает `--fit`:

![Горизонтальная картина в вертикальном видео: с полосами, обрезанная и расширенная](../gifs/fit.png)

| Значение | Результат |
|-------|--------|
| `pad` | Показывает изображение целиком между тёмными полосами. По умолчанию везде, кроме пресетов |
| `crop` | Заполняет кадр центром изображения. По умолчанию в пресетах |
| `extend` | Показывает изображение целиком и продолжает его края мозаикой |

### Общие параметры

| Параметр | Описание | Команды |
|--------|-------------|--------------|
| `--input`, `-i` | Исходное изображение или видео | все |
| `--output`, `-o` | Путь к результату: `.mp4`, `.mov`, `.m4v` или `.mkv` для видео, `.png` или `.jpg` для изображений | все |
| `--pool`, `-p` | Каталог со своими плитками | все |
| `--stride`, `-s` | Размер плитки в пикселях, от 1 до 500 (по умолчанию `10`) | все, кроме `preset` и `quick-test` |
| `--resolution`, `-r` | Размер видео | `satisfying`, `timelapse`, `comparison` |
| `--fit` | См. [Форма видео](#форма-видео) | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--music`, `-m` | Музыкальный файл, повторяется по длине видео, плавно начинается и затихает | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--title` | Текст в начале видео | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--progress` | Индикатор выполнения внутри видео, со скоростью и оставшимся временем | `satisfying`, `timelapse` |

**Разрешения:** `360p`, `480p`, `720p`, `1080p`, `1440p`, `4k`, `shorts` (1080x1920), `square` (1080x1080) и `auto`, которое следует за размером мозаики, но не превышает 4K.

`mosavid --quiet <command>` выводит только ошибки, `mosavid --verbose <command>` выводит больше сведений.

## Свои плитки

```bash
mosavid image -i photo.jpg -o mosaic.png --pool path/to/your/images
```

В каталоге должны быть файлы `.jpg`, `.jpeg`, `.png` или `.webp`. Из чего складывается хорошая коллекция:

- **Много цветов.** Каждая плитка выбирается по среднему цвету. Несколько сотен изображений от очень тёмных до очень светлых, среди них несколько ярких, подойдут почти к любому фото.
- **Простые изображения.** При размере от 10 до 30 пикселей узнаваемы только выразительные формы. Плитки представляют собой квадраты, вырезанные из центра, поэтому главный объект должен быть посередине.

Встроенная коллекция создана скриптом [`scripts/build_pool.py`](../../scripts/build_pool.py).

## Python API

Командная строка служит тонкой обёрткой над классами, которые можно использовать напрямую:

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

Изображения представлены массивами NumPy в порядке каналов BGR, как в OpenCV. Внутренние модули ещё могут меняться между минорными версиями, поэтому закрепите версию, если строите на них своё.

## Как это работает

1. **Загрузка плиток.** Каждое изображение коллекции обрезается до квадрата и масштабируется до размера плитки, а его средний цвет сохраняется.
2. **Разбиение фото.** Фото превращается в сетку ячеек по `--stride` пикселей. Крайние пиксели, которые не заполняют ячейку целиком, отбрасываются.
3. **Подбор.** Каждая ячейка получает плитку с самым близким средним цветом (евклидово расстояние).
4. **Анимация.** Генераторы постепенно укладывают плитки на чистый холст. Последний кадр сборки в точности совпадает со статичной мозаикой.
5. **Кодирование.** Кадры сразу передаются в ffmpeg как H.264 с цветами BT.709. Музыка и звуки плиток добавляются при кодировании, а по пути результата появляется только готовый файл.

<details>
<summary><strong>Структура проекта</strong></summary>

```text
mosavid/
  cli.py         команды и параметры
  media.py       чтение, кодирование и звук через ffmpeg
  core/          загрузка плиток, подбор цвета, мозаика, формы изображений
  generators/    видео сборки, таймлапсы и сравнения
  effects/       анимации плиток, переходы, титры, индикатор выполнения
  audio/         музыка и звуки плиток
  config/        пресеты, разрешения, значения по умолчанию
  tiles/         встроенные произведения и сведения о них
scripts/         пересоздают коллекцию плиток и изображения этой страницы
tests/           тесты
```

</details>

### Скорость

Измерено на Apple M6 с [примером 1500x1000](../../examples/great-wave.jpg):

| Команда | Время |
|---------|------|
| `image`, 15 000 плиток | 0,5 с |
| `quick-test`, 8 с видео | 0,6 с |
| `timelapse --duration 15` в 1080p | 3 с |
| `timelapse --duration 15` в 4K | 12 с |
| `preset short`, 60 с видео | 7 с |
| `video`, 5 с в 1080p, 30 fps | 21 с |

## Решение проблем

<details>
<summary><strong>Видео получилось очень длинным</strong></summary>

Длительность видео `satisfying` равна числу плиток, делённому на `--tiles-per-second`. Увеличьте `--stride` или `--tiles-per-second` либо используйте `timelapse --duration` или `preset`: они держат заданную длительность.

</details>

<details>
<summary><strong>Одна и та же плитка повторяется снова и снова</strong></summary>

Однородная область, например чистое небо, одного цвета, и ближайшая плитка каждый раз одна и та же. Чем больше в коллекции изображений близкого цвета, тем разнообразнее мозаика.

</details>

<details>
<summary><strong>Цвета выглядят тусклыми или неверными</strong></summary>

В коллекции нет плиток, близких к недостающим цветам. Добавьте изображения с яркими цветами либо очень тёмные или очень светлые.

</details>

<details>
<summary><strong>Мозаику трудно узнать</strong></summary>

Плитки слишком велики для этого изображения. Уменьшите `--stride` или возьмите фото побольше. Как правило, чтобы узнать лицо, нужно не меньше 80 плиток по длинной стороне.

</details>

<details>
<summary><strong>Ошибка «Unknown file type»</strong></summary>

Формат определяется путём к результату. Используйте `.mp4`, `.mov`, `.m4v` или `.mkv` для видео и `.png` или `.jpg` для изображений.

</details>

<details>
<summary><strong>В титрах не хватает букв</strong></summary>

Для титра нужен установленный шрифт, в котором есть его буквы. В Linux его можно установить командой `apt install fonts-dejavu-core`, а для китайского, японского и корейского командой `apt install fonts-noto-cjk`. В образе Docker есть DejaVu Sans.

</details>

Другая проблема? [Создайте issue](https://github.com/aliyilmazco/mosavid/issues/new/choose).

## Участие в проекте

Сообщения об ошибках, идеи и pull request приветствуются. В [CONTRIBUTING.md](../../CONTRIBUTING.md) описаны настройка и проверки, а в [CHANGELOG.md](../../CHANGELOG.md) изменения каждой версии.

## Источники изображений

На всех изображениях показаны произведения из общественного достояния.

- **Плитки:** 800 произведений из [Art Institute of Chicago](https://www.artic.edu/open-access/open-access-images), опубликованных под [CC0](https://creativecommons.org/publicdomain/zero/1.0/); названия, авторы и ссылки перечислены в [CREDITS.csv](../../mosavid/tiles/CREDITS.csv)
- **«Большая волна»**, Кацусика Хокусай: [The Metropolitan Museum of Art](https://www.metmuseum.org/art/collection/search/45434), CC0
- **«Мона Лиза»**, Леонардо да Винчи: [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Mona_Lisa,_by_Leonardo_da_Vinci,_from_C2RMF_retouched.jpg), общественное достояние

## Лицензия

[MIT](../../LICENSE)
