<h1 align="center">mosavid</h1>

<p align="center">
  <strong>Ein Foto aus Hunderten kleiner Kunstwerke neu zusammensetzen und dabei im Video zusehen.</strong><br>
  Ein Befehlszeilenprogramm für Fotomosaike, Aufbauvideos, Zeitraffer, Vorher-Nachher-Clips und in Mosaike verwandelte Videos.
</p>

<p align="center">
  <a href="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://pypi.org/project/mosavid/"><img alt="PyPI" src="https://img.shields.io/pypi/v/mosavid"></a>
  <img alt="Python 3.10 bis 3.14" src="https://img.shields.io/badge/python-3.10%20to%203.14-blue">
  <img alt="Linux, macOS, Windows" src="https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey">
  <a href="../../LICENSE"><img alt="MIT-Lizenz" src="https://img.shields.io/badge/license-MIT-green"></a>
</p>

<p align="center">
  <a href="../../README.md">English</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.es.md">Español</a> ·
  <b>Deutsch</b> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.pt-BR.md">Português (Brasil)</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <img alt="Hokusais Große Welle entsteht spiralförmig aus kleinen Kunstwerken neu" src="../gifs/satisfying.gif">
</p>

<p align="center">
  <a href="#installation">Installation</a> ·
  <a href="#schnellstart">Schnellstart</a> ·
  <a href="#befehle">Befehle</a> ·
  <a href="#gestaltung">Gestaltung</a> ·
  <a href="#eigene-kacheln">Eigene Kacheln</a> ·
  <a href="#python-api">Python API</a> ·
  <a href="#so-funktioniert-es">So funktioniert es</a> ·
  <a href="#fehlerbehebung">Fehlerbehebung</a>
</p>

## Funktionen

- **Sechs Arten von Ergebnissen:** Mosaikbilder, Aufbauvideos, Zeitraffer, Vergleiche, Plattformvorlagen und in Mosaike verwandelte Videos
- **Sofort einsatzbereit:** 800 gemeinfreie Kunstwerke sind als Kacheln enthalten, eigene Bilder gehen auch
- **Zum Teilen gemacht:** acht Vorlagen für Shorts, Reels, TikTok, 1080p und 4K, die ihre Längenvorgabe immer einhalten
- **Volle Kontrolle über das Aussehen:** 6 Kachelanimationen, 6 Reihenfolgen, 5 Vergleichsstile, beliebige Kachelgröße
- **Ton:** Hintergrundmusik, die passend zur Videolänge wiederholt und ein- und ausgeblendet wird, und ein leises Geräusch für jede gesetzte Kachel
- **Nie verzerrt:** Bilder bekommen Ränder, werden zugeschnitten oder auf die Videoform erweitert, aber nicht gestreckt
- **Läuft überall:** H.264- und AAC-Dateien für Browser, Smartphones und soziale Netzwerke
- **Sonst nichts zu installieren:** ffmpeg ist im Paket enthalten

## Installation

mosavid braucht Python 3.10 oder neuer und läuft unter Linux, macOS und Windows.

```bash
pip install mosavid
```

Mit [pipx](https://pipx.pypa.io) bleibt es von anderen Paketen getrennt:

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

Das aktuelle Verzeichnis wird als `/work` eingebunden, daher sind Ein- und Ausgabepfade relativ dazu.

</details>

<details>
<summary><strong>Aus dem Quellcode</strong></summary>

```bash
git clone https://github.com/aliyilmazco/mosavid.git
cd mosavid
pip install -e ".[dev]"
```

</details>

## Schnellstart

```bash
# Zum Ausprobieren: 8 Sekunden Video in niedriger Auflösung, in etwa einer Sekunde gerendert
mosavid quick-test -i photo.jpg -o test.mp4

# Nur das Mosaik, als Bild
mosavid image -i photo.jpg -o mosaic.png

# Ein Hochformatvideo für soziale Medien, mit Kachelgeräuschen und eigener Musik
mosavid preset -i photo.jpg --preset short --music song.mp3 -o short.mp4
```

Kein Foto zur Hand? Die Große Welle und die Mona Lisa liegen in [`examples/`](../../examples).

## Befehle

| Befehl | Ergebnis |
|---------|--------|
| [`image`](#image) | Ein Mosaik als PNG oder JPEG |
| [`satisfying`](#satisfying) | Die Kacheln fallen einzeln an ihren Platz |
| [`timelapse`](#timelapse) | Ein Aufbau, der genau so lange dauert wie angegeben |
| [`comparison`](#comparison) | Original und Mosaik in einem Video |
| [`preset`](#preset) | Fertige Einstellungen für eine Plattform |
| [`video`](#video) | Jedes Einzelbild eines Videos wird zum Mosaik |
| `quick-test` | Eine kleine Vorschau, um ein Bild und seine Kacheln zu prüfen |
| `list-options` | Alle Vorlagen, Auflösungen, Animationen und Reihenfolgen |

`mosavid <command> --help` zeigt alle Optionen mit ihren Standardwerten. Ohne `--output` landen die Ergebnisse in `data/`.

### `image`

```bash
mosavid image -i photo.jpg -o mosaic.png --stride 10
```

![Mosaik der Großen Welle aus kleinen Kunstwerken](../gifs/image.png)

`--aspect-ratio 16:9`, `9:16` oder `1:1` erweitert das Bild auf eine andere Form und füllt die neue Fläche mit Mosaik.

### `satisfying`

```bash
mosavid satisfying -i photo.jpg -o build.mp4 \
  --stride 20 --tiles-per-second 200 --order spiral
```

| Option | Beschreibung | Standard |
|--------|-------------|---------|
| `--tiles-per-second`, `-t` | Tempo des Aufbaus (`0.1` bis `1000`) | `5` |
| `--animation`, `-a` | Wie eine Kachel erscheint, siehe [Animationen](#animationen) | `drop_in` |
| `--order` | Welche Kachel als Nächstes kommt, siehe [Reihenfolgen](#reihenfolgen) | `row_by_row` |
| `--sound-effects` | Spielt ein leises Geräusch ab, wenn Kacheln landen | aus |
| `--easing`, `--no-easing` | Langsamer Anfang und langsames Ende oder gleichbleibendes Tempo | an |
| `--fps` | Bilder pro Sekunde (1 bis 120) | `30` |

Die voraussichtliche Länge wird vor dem Rendern angezeigt. Das Standardtempo ist ruhig: Ein Foto mit 1500x1000 Pixeln hat 15.000 Kacheln zu je 10 Pixeln, das ergibt 50 Minuten Video. Für ein kürzeres Video helfen größere Kacheln oder ein höheres Tempo, oder eine [Vorlage](#preset) wählt das Tempo.

### `timelapse`

```bash
mosavid timelapse -i photo.jpg -o timelapse.mp4 \
  --duration 15 --adaptive --order diagonal
```

![Zeitraffer des diagonal entstehenden Mosaiks](../gifs/timelapse.gif)

| Option | Beschreibung | Standard |
|--------|-------------|---------|
| `--duration`, `-d` | Länge des Videos in Sekunden | `30` |
| `--order` | Welche Kachel als Nächstes kommt | `row_by_row` |
| `--adaptive` | Beginnt und endet langsam; mit `--no-easing` wird es nur schneller | aus |

### `comparison`

```bash
mosavid comparison -i photo.jpg -o comparison.mp4 --style slider
```

![Ein Schieberegler bewegt sich zwischen Originalbild und Mosaik](../gifs/comparison.gif)

| Option | Beschreibung | Standard |
|--------|-------------|---------|
| `--style` | `wipe`, `fade`, `slide`, `slider` oder `side_by_side` | `wipe` |
| `--hold-time` | Wie viele Sekunden jedes Bild zu sehen ist | `3` |
| `--transition-time` | Dauer des Übergangs zwischen den Bildern in Sekunden | `2` |

### `preset`

```bash
mosavid preset -i photo.jpg -o reel.mp4 --preset instagram_reel
```

<img align="right" width="200" alt="Hochformatvideo der Mona Lisa, die von der Mitte aus entsteht" src="../gifs/preset.gif">

| Vorlage | Video | Länge | Animation, Reihenfolge |
|--------|-------|--------|------------------|
| `short` | 1080x1920 | 15 bis 60 s | `pop`, `random` |
| `instagram_reel` | 1080x1920 | 15 bis 90 s | `pop`, `center_out` |
| `tiktok` | 1080x1920 | 10 bis 60 s | `slide_in`, `random` |
| `standard` | 1920x1080 | 1 bis 3 min | `drop_in`, `row_by_row` |
| `satisfying` | 1920x1080 | 3 bis 10 min | `fade_in`, `spiral` |
| `timelapse` | 1920x1080 | 30 bis 60 s | `none`, `row_by_row` |
| `4k_showcase` | 3840x2160, 60 fps | 2 bis 5 min | `fade_in`, `row_by_row` |
| `quick_demo` | 1280x720 | 5 bis 30 s | `none`, `row_by_row` |

Das Tempo passt sich der Anzahl der Kacheln an, sodass das Video immer innerhalb dieser Länge bleibt. Alle Vorlagen außer `timelapse` und `quick_demo` haben Kachelgeräusche.

<br clear="right">

### `video`

```bash
mosavid video -i clip.mp4 -o mosaic.mp4 --stride 12 --overlay-ratio 0.3
```

![Ein bewegtes Mosaik mit dem Originalvideo in der Ecke](../gifs/video.gif)

Bildrate und Ton des Eingabevideos bleiben erhalten. `--overlay-ratio` zeigt das Original in der Ecke, höchstens halb so groß wie das Bild.

## Gestaltung

### Kachelgröße

`--stride` ist die Größe einer Kachel in Pixeln des Eingabebilds. Kleine Kacheln zeigen mehr Details, bei großen sind die einzelnen Kunstwerke zu erkennen.

![Das Gesicht der Mona Lisa mit Kacheln von 8, 16 und 32 Pixeln](../gifs/strides.png)

### Animationen

![Alle Kachelanimationen nebeneinander](../gifs/animations.gif)

`drop_in`, `fade_in`, `slide_in`, `pop`, `scale_up` und `rotate_in`, hier mit großen Kacheln und in Zeitlupe. `none` setzt die Kacheln ohne Bewegung.

### Reihenfolgen

![Alle Reihenfolgen nebeneinander](../gifs/orders.gif)

`row_by_row`, `column_by_column`, `random`, `spiral`, `center_out` und `diagonal`.

### Videoform

Ein Foto im Querformat füllt kein Hochformatvideo. `--fit` legt fest, was dann passiert:

![Ein querformatiges Bild im Hochformatvideo: mit Balken, zugeschnitten und erweitert](../gifs/fit.png)

| Wert | Wirkung |
|-------|--------|
| `pad` | Zeigt das ganze Bild zwischen dunklen Balken. Standard, außer bei Vorlagen |
| `crop` | Füllt das Video mit der Bildmitte. Standard bei Vorlagen |
| `extend` | Zeigt das ganze Bild und setzt seine Ränder als Mosaik fort |

### Gemeinsame Optionen

| Option | Beschreibung | Verfügbar in |
|--------|-------------|--------------|
| `--input`, `-i` | Eingabebild oder -video | alle |
| `--output`, `-o` | Ausgabepfad: `.mp4`, `.mov`, `.m4v` oder `.mkv` für Videos, `.png` oder `.jpg` für Bilder | alle |
| `--pool`, `-p` | Verzeichnis mit eigenen Kacheln | alle |
| `--stride`, `-s` | Kachelgröße in Pixeln, 1 bis 500 (Standard: `10`) | alle außer `preset` und `quick-test` |
| `--resolution`, `-r` | Größe des Videos | `satisfying`, `timelapse`, `comparison` |
| `--fit` | Siehe [Videoform](#videoform) | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--music`, `-m` | Musikdatei, wird bis zur Videolänge wiederholt und ein- und ausgeblendet | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--title` | Text am Anfang des Videos | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--progress` | Fortschrittsbalken im Video, mit Tempo und verbleibender Zeit | `satisfying`, `timelapse` |

**Auflösungen:** `360p`, `480p`, `720p`, `1080p`, `1440p`, `4k`, `shorts` (1080x1920), `square` (1080x1080) und `auto`, das sich nach der Größe des Mosaiks richtet und bei 4K endet.

`mosavid --quiet <command>` zeigt nur Fehler, `mosavid --verbose <command>` zeigt mehr Informationen.

## Eigene Kacheln

```bash
mosavid image -i photo.jpg -o mosaic.png --pool path/to/your/images
```

Das Verzeichnis muss `.jpg`-, `.jpeg`-, `.png`- oder `.webp`-Dateien enthalten. Das macht eine gute Sammlung aus:

- **Viele Farben.** Jede Kachel wird nach ihrer Durchschnittsfarbe ausgewählt. Einige Hundert Bilder von sehr dunkel bis sehr hell, darunter ein paar kräftige Farben, kommen an jedes Foto nah heran.
- **Einfache Bilder.** Bei 10 bis 30 Pixeln sind nur markante Formen zu erkennen. Kacheln sind Quadrate aus der Bildmitte, das Motiv gehört also in die Mitte.

Die mitgelieferte Sammlung wurde mit [`scripts/build_pool.py`](../../scripts/build_pool.py) erstellt.

## Python API

Die Befehlszeile ist eine dünne Schicht über Klassen, die sich auch direkt verwenden lassen:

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

Bilder sind NumPy-Arrays in der BGR-Reihenfolge von OpenCV. Die internen Module können sich zwischen Nebenversionen noch ändern. Wer darauf aufbaut, sollte die Version festlegen.

## So funktioniert es

1. **Kacheln laden.** Jedes Bild der Sammlung wird quadratisch zugeschnitten und auf die Kachelgröße skaliert, und seine Durchschnittsfarbe wird gespeichert.
2. **Foto aufteilen.** Das Foto wird zu einem Raster aus Zellen mit `--stride` Pixeln. Randpixel, die keine ganze Zelle füllen, fallen weg.
3. **Zuordnen.** Jede Zelle bekommt die Kachel mit der ähnlichsten Durchschnittsfarbe (euklidischer Abstand).
4. **Animieren.** Die Generatoren setzen die Kacheln nach und nach auf eine leere Fläche. Das letzte Bild des Aufbaus entspricht exakt dem statischen Mosaik.
5. **Kodieren.** Die Einzelbilder gehen direkt an ffmpeg, als H.264 mit BT.709-Farben. Musik und Kachelgeräusche werden dazugemischt, und am Ausgabepfad erscheint nur eine vollständige Datei.

<details>
<summary><strong>Projektaufbau</strong></summary>

```text
mosavid/
  cli.py         Befehle und Optionen
  media.py       Lesen, Kodieren und Ton mit ffmpeg
  core/          Kacheln laden, Farben zuordnen, Mosaik, Bildformen
  generators/    Aufbau-, Zeitraffer- und Vergleichsvideos
  effects/       Kachelanimationen, Übergänge, Titel, Fortschrittsbalken
  audio/         Musik und Kachelgeräusche
  config/        Vorlagen, Auflösungen, Standardwerte
  tiles/         mitgelieferte Kunstwerke und ihre Nachweise
scripts/         erzeugen die Kachelsammlung und die Bilder dieser Seite neu
tests/           Tests
```

</details>

### Geschwindigkeit

Gemessen auf einem Apple M6 mit dem [Beispiel in 1500x1000](../../examples/great-wave.jpg):

| Befehl | Zeit |
|---------|------|
| `image`, 15.000 Kacheln | 0,5 s |
| `quick-test`, 8 s Video | 0,6 s |
| `timelapse --duration 15` in 1080p | 3 s |
| `timelapse --duration 15` in 4K | 12 s |
| `preset short`, 60 s Video | 7 s |
| `video`, 5 s in 1080p mit 30 fps | 21 s |

## Fehlerbehebung

<details>
<summary><strong>Das Video ist sehr lang</strong></summary>

Die Länge eines `satisfying`-Videos ist die Anzahl der Kacheln geteilt durch `--tiles-per-second`. Abhilfe schaffen ein höherer Wert für `--stride` oder `--tiles-per-second` oder aber `timelapse --duration` und `preset`, die eine feste Länge einhalten.

</details>

<details>
<summary><strong>Dieselbe Kachel taucht immer wieder auf</strong></summary>

Eine gleichmäßige Fläche wie ein klarer Himmel hat nur eine Farbe, und die passendste Kachel ist jedes Mal dieselbe. Eine Sammlung mit mehr Bildern in dieser Farbe sorgt für Abwechslung.

</details>

<details>
<summary><strong>Die Farben wirken flach oder falsch</strong></summary>

In der Sammlung gibt es keine Kachel, die den fehlenden Farben nahekommt. Hier helfen zusätzliche Bilder mit kräftigen Farben oder sehr dunkle und sehr helle Bilder.

</details>

<details>
<summary><strong>Das Motiv ist im Mosaik schwer zu erkennen</strong></summary>

Die Kacheln sind für das Bild zu groß. Hier hilft ein kleinerer Wert für `--stride` oder ein größeres Foto. Als Faustregel sind mindestens 80 Kacheln entlang der längeren Seite nötig, um ein Gesicht zu erkennen.

</details>

<details>
<summary><strong>Fehler „Unknown file type“</strong></summary>

Der Ausgabepfad bestimmt das Format: `.mp4`, `.mov`, `.m4v` oder `.mkv` für Videos, `.png` oder `.jpg` für Bilder.

</details>

<details>
<summary><strong>In Titeln fehlen Buchstaben</strong></summary>

Für den Titel muss eine Schrift installiert sein, die seine Buchstaben enthält. Unter Linux geht das mit `apt install fonts-dejavu-core`, für Chinesisch, Japanisch und Koreanisch mit `apt install fonts-noto-cjk`. Das Docker-Image enthält DejaVu Sans.

</details>

Ein anderes Problem? Bitte [ein Issue eröffnen](https://github.com/aliyilmazco/mosavid/issues/new/choose).

## Mitwirken

Fehlerberichte, Ideen und Pull Requests sind willkommen. [CONTRIBUTING.md](../../CONTRIBUTING.md) erklärt die Einrichtung und die Prüfungen, [CHANGELOG.md](../../CHANGELOG.md) führt die Änderungen jeder Version auf.

## Bildnachweise

Alle Bilder zeigen gemeinfreie Werke.

- **Kacheln:** 800 Werke aus dem [Art Institute of Chicago](https://www.artic.edu/open-access/open-access-images), veröffentlicht unter [CC0](https://creativecommons.org/publicdomain/zero/1.0/) und mit Titel, Künstler und Link in [CREDITS.csv](../../mosavid/tiles/CREDITS.csv) aufgeführt
- **Die Große Welle** von Katsushika Hokusai: [The Metropolitan Museum of Art](https://www.metmuseum.org/art/collection/search/45434), CC0
- **Mona Lisa** von Leonardo da Vinci: [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Mona_Lisa,_by_Leonardo_da_Vinci,_from_C2RMF_retouched.jpg), gemeinfrei

## Lizenz

[MIT](../../LICENSE)
