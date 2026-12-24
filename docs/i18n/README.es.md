<h1 align="center">mosavid</h1>

<p align="center">
  <strong>Reconstruye una foto con cientos de pequeñas obras de arte y observa el proceso en un vídeo.</strong><br>
  Una herramienta de línea de comandos para fotomosaicos, vídeos de construcción, timelapses, clips de antes y después y mosaicos de vídeo a vídeo.
</p>

<p align="center">
  <a href="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://pypi.org/project/mosavid/"><img alt="PyPI" src="https://img.shields.io/pypi/v/mosavid"></a>
  <img alt="Python 3.10 a 3.14" src="https://img.shields.io/badge/python-3.10%20to%203.14-blue">
  <img alt="Linux, macOS, Windows" src="https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey">
  <a href="../../LICENSE"><img alt="Licencia MIT" src="https://img.shields.io/badge/license-MIT-green"></a>
</p>

<p align="center">
  <a href="../../README.md">English</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <b>Español</b> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.pt-BR.md">Português (Brasil)</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <img alt="La gran ola de Hokusai, reconstruida en espiral con pequeñas obras de arte" src="../gifs/satisfying.gif">
</p>

<p align="center">
  <a href="#instalación">Instalación</a> ·
  <a href="#inicio-rápido">Inicio rápido</a> ·
  <a href="#comandos">Comandos</a> ·
  <a href="#apariencia">Apariencia</a> ·
  <a href="#tus-propias-teselas">Tus propias teselas</a> ·
  <a href="#python-api">Python API</a> ·
  <a href="#cómo-funciona">Cómo funciona</a> ·
  <a href="#solución-de-problemas">Solución de problemas</a>
</p>

## Características

- **Seis tipos de resultado:** imágenes de mosaico, vídeos de construcción, timelapses, comparaciones, ajustes predefinidos para plataformas y mosaicos de vídeo a vídeo
- **Listo para usar:** incluye 800 obras de arte de dominio público como teselas, o puedes usar tus propias imágenes
- **Pensado para compartir:** ocho ajustes predefinidos para Shorts, Reels, TikTok, 1080p y 4K que siempre respetan su límite de duración
- **Control del aspecto:** 6 animaciones de teselas, 6 órdenes de colocación, 5 estilos de comparación y cualquier tamaño de tesela
- **Sonido:** música de fondo que se repite hasta la duración del vídeo, con fundidos de entrada y salida, y un sonido suave por cada tesela colocada
- **Sin deformaciones:** las imágenes se completan con bandas, se recortan o se extienden hasta la forma del vídeo, pero no se estiran
- **Se reproduce en todas partes:** archivos H.264 y AAC para navegadores, teléfonos y redes sociales
- **No hay que instalar nada más:** ffmpeg viene con el paquete

## Instalación

mosavid necesita Python 3.10 o posterior y funciona en Linux, macOS y Windows.

```bash
pip install mosavid
```

Para mantenerlo separado de tus otros paquetes, usa [pipx](https://pipx.pypa.io):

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

El directorio actual se monta como `/work`, así que las rutas de entrada y salida son relativas a él.

</details>

<details>
<summary><strong>Desde el código fuente</strong></summary>

```bash
git clone https://github.com/aliyilmazco/mosavid.git
cd mosavid
pip install -e ".[dev]"
```

</details>

## Inicio rápido

```bash
# Para ver si te gusta: 8 segundos de vídeo en baja resolución, listos en un segundo aproximadamente
mosavid quick-test -i photo.jpg -o test.mp4

# Solo el mosaico, como imagen
mosavid image -i photo.jpg -o mosaic.png

# Un vídeo vertical para redes sociales, con sonidos de teselas y tu propia música
mosavid preset -i photo.jpg --preset short --music song.mp3 -o short.mp4
```

¿No tienes una foto a mano? La gran ola y la Mona Lisa están en [`examples/`](../../examples).

## Comandos

| Comando | Resultado |
|---------|--------|
| [`image`](#image) | Un mosaico en PNG o JPEG |
| [`satisfying`](#satisfying) | Las teselas caen en su sitio una a una |
| [`timelapse`](#timelapse) | Una construcción que dura exactamente lo que tú digas |
| [`comparison`](#comparison) | El original y el mosaico en un solo vídeo |
| [`preset`](#preset) | Ajustes ya preparados para una plataforma |
| [`video`](#video) | Cada fotograma de un vídeo se convierte en un mosaico |
| `quick-test` | Una pequeña vista previa para probar una imagen y sus teselas |
| `list-options` | Todos los ajustes predefinidos, resoluciones, animaciones y órdenes |

`mosavid <command> --help` muestra todas las opciones con su valor predeterminado. Los resultados se guardan en `data/`, salvo que indiques `--output`.

### `image`

```bash
mosavid image -i photo.jpg -o mosaic.png --stride 10
```

![Mosaico de La gran ola hecho con pequeñas obras de arte](../gifs/image.png)

`--aspect-ratio 16:9`, `9:16` o `1:1` extiende la imagen a otra forma y rellena la zona nueva con mosaico.

### `satisfying`

```bash
mosavid satisfying -i photo.jpg -o build.mp4 \
  --stride 20 --tiles-per-second 200 --order spiral
```

| Opción | Descripción | Predeterminado |
|--------|-------------|---------|
| `--tiles-per-second`, `-t` | Velocidad de construcción (de `0.1` a `1000`) | `5` |
| `--animation`, `-a` | Cómo llega cada tesela, consulta [Animaciones](#animaciones) | `drop_in` |
| `--order` | Qué tesela va después, consulta [Órdenes de colocación](#órdenes-de-colocación) | `row_by_row` |
| `--sound-effects` | Reproduce un sonido suave cuando se coloca una tesela | no |
| `--easing`, `--no-easing` | Inicio y final lentos, o velocidad constante | sí |
| `--fps` | Fotogramas por segundo (de 1 a 120) | `30` |

La duración prevista se muestra antes de empezar el renderizado. La velocidad predeterminada es tranquila: una foto de 1500x1000 tiene 15 000 teselas de 10 píxeles, es decir, 50 minutos de vídeo. Para un vídeo más corto, usa teselas más grandes o más velocidad, o deja que un [ajuste predefinido](#preset) elija la velocidad.

### `timelapse`

```bash
mosavid timelapse -i photo.jpg -o timelapse.mp4 \
  --duration 15 --adaptive --order diagonal
```

![Timelapse del mosaico construyéndose en diagonal](../gifs/timelapse.gif)

| Opción | Descripción | Predeterminado |
|--------|-------------|---------|
| `--duration`, `-d` | Duración del vídeo en segundos | `30` |
| `--order` | Qué tesela va después | `row_by_row` |
| `--adaptive` | Empieza y termina despacio; con `--no-easing` solo acelera | no |

### `comparison`

```bash
mosavid comparison -i photo.jpg -o comparison.mp4 --style slider
```

![Un deslizador que se mueve entre la imagen original y el mosaico](../gifs/comparison.gif)

| Opción | Descripción | Predeterminado |
|--------|-------------|---------|
| `--style` | `wipe`, `fade`, `slide`, `slider` o `side_by_side` | `wipe` |
| `--hold-time` | Segundos que se muestra cada imagen | `3` |
| `--transition-time` | Segundos que tarda el paso de una imagen a la otra | `2` |

### `preset`

```bash
mosavid preset -i photo.jpg -o reel.mp4 --preset instagram_reel
```

<img align="right" width="200" alt="Vídeo vertical de la Mona Lisa construyéndose desde el centro" src="../gifs/preset.gif">

| Ajuste | Vídeo | Duración | Animación, orden |
|--------|-------|--------|------------------|
| `short` | 1080x1920 | de 15 a 60 s | `pop`, `random` |
| `instagram_reel` | 1080x1920 | de 15 a 90 s | `pop`, `center_out` |
| `tiktok` | 1080x1920 | de 10 a 60 s | `slide_in`, `random` |
| `standard` | 1920x1080 | de 1 a 3 min | `drop_in`, `row_by_row` |
| `satisfying` | 1920x1080 | de 3 a 10 min | `fade_in`, `spiral` |
| `timelapse` | 1920x1080 | de 30 a 60 s | `none`, `row_by_row` |
| `4k_showcase` | 3840x2160, 60 fps | de 2 a 5 min | `fade_in`, `row_by_row` |
| `quick_demo` | 1280x720 | de 5 a 30 s | `none`, `row_by_row` |

La velocidad se adapta al número de teselas, así que el vídeo siempre queda dentro de esta duración. Todos los ajustes predefinidos, excepto `timelapse` y `quick_demo`, tienen sonidos de teselas.

<br clear="right">

### `video`

```bash
mosavid video -i clip.mp4 -o mosaic.mp4 --stride 12 --overlay-ratio 0.3
```

![Un mosaico en movimiento con el vídeo original en la esquina](../gifs/video.gif)

Se conservan la frecuencia de fotogramas y el sonido del vídeo de entrada. `--overlay-ratio` muestra el original en la esquina, hasta la mitad del tamaño del fotograma.

## Apariencia

### Tamaño de las teselas

`--stride` es el tamaño de una tesela en píxeles de la imagen de entrada. Las teselas pequeñas muestran más detalle; en las grandes se distingue cada obra de arte.

![El rostro de la Mona Lisa con teselas de 8, 16 y 32 píxeles](../gifs/strides.png)

### Animaciones

![Todas las animaciones de teselas, una junto a otra](../gifs/animations.gif)

`drop_in`, `fade_in`, `slide_in`, `pop`, `scale_up` y `rotate_in`, aquí con teselas grandes y a cámara lenta. `none` coloca las teselas sin movimiento.

### Órdenes de colocación

![Todos los órdenes de colocación, uno junto a otro](../gifs/orders.gif)

`row_by_row`, `column_by_column`, `random`, `spiral`, `center_out` y `diagonal`.

### Forma del vídeo

Una foto horizontal no llena un vídeo vertical. `--fit` decide qué ocurre:

![Una imagen horizontal en un vídeo vertical: con bandas, recortada y extendida](../gifs/fit.png)

| Valor | Efecto |
|-------|--------|
| `pad` | Muestra la imagen completa entre bandas oscuras. Es el valor predeterminado, salvo en los ajustes predefinidos |
| `crop` | Llena el fotograma con el centro de la imagen. Es el valor predeterminado en los ajustes predefinidos |
| `extend` | Muestra la imagen completa y continúa sus bordes como mosaico |

### Opciones comunes

| Opción | Descripción | Disponible en |
|--------|-------------|--------------|
| `--input`, `-i` | Imagen o vídeo de entrada | todos |
| `--output`, `-o` | Ruta de salida: `.mp4`, `.mov`, `.m4v` o `.mkv` para vídeos, `.png` o `.jpg` para imágenes | todos |
| `--pool`, `-p` | Directorio con tus propias teselas | todos |
| `--stride`, `-s` | Tamaño de tesela en píxeles, de 1 a 500 (predeterminado: `10`) | todos menos `preset` y `quick-test` |
| `--resolution`, `-r` | Tamaño del vídeo | `satisfying`, `timelapse`, `comparison` |
| `--fit` | Consulta [Forma del vídeo](#forma-del-vídeo) | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--music`, `-m` | Archivo de música, repetido hasta la duración del vídeo y con fundido de entrada y salida | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--title` | Texto al principio del vídeo | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--progress` | Barra de progreso dentro del vídeo, con la velocidad y el tiempo restante | `satisfying`, `timelapse` |

**Resoluciones:** `360p`, `480p`, `720p`, `1080p`, `1440p`, `4k`, `shorts` (1080x1920), `square` (1080x1080) y `auto`, que sigue el tamaño del mosaico con un máximo de 4K.

`mosavid --quiet <command>` muestra solo los errores; `mosavid --verbose <command>` muestra más información.

## Tus propias teselas

```bash
mosavid image -i photo.jpg -o mosaic.png --pool path/to/your/images
```

El directorio debe contener archivos `.jpg`, `.jpeg`, `.png` o `.webp`. Una buena colección tiene:

- **Muchos colores.** Cada tesela se elige por su color medio. Unos cientos de imágenes, desde muy oscuras hasta muy claras y con algunos colores intensos, se aproximan a cualquier foto.
- **Imágenes sencillas.** Con 10 a 30 píxeles solo se reconocen las formas marcadas. Las teselas son cuadrados recortados del centro, así que el motivo debe estar en el medio.

La colección incluida se creó con [`scripts/build_pool.py`](../../scripts/build_pool.py).

## Python API

La línea de comandos es una capa fina sobre clases que puedes usar directamente:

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

Las imágenes son arrays de NumPy en el orden BGR de OpenCV. Los módulos internos aún pueden cambiar entre versiones menores, así que fija la versión si desarrollas sobre ellos.

## Cómo funciona

1. **Cargar las teselas.** Cada imagen de la colección se recorta en forma de cuadrado, se escala al tamaño de la tesela y se guarda su color medio.
2. **Dividir la foto.** La foto se convierte en una cuadrícula de celdas de `--stride` píxeles. Los píxeles del borde que no llenan una celda completa se descartan.
3. **Emparejar.** Cada celda recibe la tesela cuyo color medio es más cercano (distancia euclídea).
4. **Animar.** Los generadores colocan las teselas a lo largo del tiempo sobre un lienzo limpio. El último fotograma de la construcción es exactamente el mosaico estático.
5. **Codificar.** Los fotogramas pasan directamente a ffmpeg como H.264 con colores BT.709. Se mezclan la música y los sonidos de las teselas, y en la ruta de salida solo aparece un archivo completo.

<details>
<summary><strong>Estructura del proyecto</strong></summary>

```text
mosavid/
  cli.py         comandos y opciones
  media.py       lectura, codificación y audio con ffmpeg
  core/          carga de teselas, comparación de colores, mosaico, formas de imagen
  generators/    vídeos de construcción, timelapse y comparación
  effects/       animaciones de teselas, transiciones, títulos, barra de progreso
  audio/         música y sonidos de teselas
  config/        ajustes predefinidos, resoluciones, valores predeterminados
  tiles/         obras incluidas y sus créditos
scripts/         regeneran la colección de teselas y las imágenes de esta página
tests/           pruebas
```

</details>

### Velocidad

Medido en un Apple M6 con el [ejemplo de 1500x1000](../../examples/great-wave.jpg):

| Comando | Tiempo |
|---------|------|
| `image`, 15 000 teselas | 0,5 s |
| `quick-test`, 8 s de vídeo | 0,6 s |
| `timelapse --duration 15` en 1080p | 3 s |
| `timelapse --duration 15` en 4K | 12 s |
| `preset short`, 60 s de vídeo | 7 s |
| `video`, 5 s en 1080p y 30 fps | 21 s |

## Solución de problemas

<details>
<summary><strong>El vídeo es muy largo</strong></summary>

La duración de un vídeo `satisfying` es el número de teselas dividido entre `--tiles-per-second`. Aumenta `--stride` o `--tiles-per-second`, o usa `timelapse --duration` o un `preset`, que mantienen una duración fija.

</details>

<details>
<summary><strong>La misma tesela aparece una y otra vez</strong></summary>

Una zona uniforme, como un cielo despejado, tiene un solo color, y la tesela más cercana es siempre la misma. Una colección con más imágenes próximas a ese color da más variedad.

</details>

<details>
<summary><strong>Los colores se ven apagados o incorrectos</strong></summary>

La colección no tiene ninguna tesela cercana a los colores que faltan. Añade imágenes de colores intensos, o muy oscuras o muy claras.

</details>

<details>
<summary><strong>El mosaico es difícil de reconocer</strong></summary>

Las teselas son demasiado grandes para la imagen. Reduce `--stride` o empieza con una foto más grande. Como regla general, para reconocer una cara hacen falta al menos 80 teselas en el lado más largo.

</details>

<details>
<summary><strong>Error "Unknown file type"</strong></summary>

La ruta de salida decide el formato. Usa `.mp4`, `.mov`, `.m4v` o `.mkv` para vídeos, y `.png` o `.jpg` para imágenes.

</details>

<details>
<summary><strong>Faltan letras en los títulos</strong></summary>

El título necesita una fuente instalada que contenga sus letras. En Linux, instala una con `apt install fonts-dejavu-core`, o con `apt install fonts-noto-cjk` para chino, japonés y coreano. La imagen de Docker incluye DejaVu Sans.

</details>

¿Otro problema? [Abre un issue](https://github.com/aliyilmazco/mosavid/issues/new/choose).

## Contribuir

Los informes de errores, las ideas y los pull requests son bienvenidos. [CONTRIBUTING.md](../../CONTRIBUTING.md) explica la preparación y las comprobaciones, y [CHANGELOG.md](../../CHANGELOG.md) recoge los cambios de cada versión.

## Créditos de las imágenes

Todas las imágenes muestran obras de dominio público.

- **Teselas:** 800 obras del [Art Institute of Chicago](https://www.artic.edu/open-access/open-access-images), publicadas bajo [CC0](https://creativecommons.org/publicdomain/zero/1.0/) y recogidas con título, artista y enlace en [CREDITS.csv](../../mosavid/tiles/CREDITS.csv)
- **La gran ola**, de Katsushika Hokusai: [The Metropolitan Museum of Art](https://www.metmuseum.org/art/collection/search/45434), CC0
- **Mona Lisa**, de Leonardo da Vinci: [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Mona_Lisa,_by_Leonardo_da_Vinci,_from_C2RMF_retouched.jpg), dominio público

## Licencia

[MIT](../../LICENSE)
