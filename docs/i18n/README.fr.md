<h1 align="center">mosavid</h1>

<p align="center">
  <strong>Reconstruisez une photo avec des centaines de petites œuvres d'art et regardez-la se former en vidéo.</strong><br>
  Un outil en ligne de commande pour les photomosaïques, les vidéos de construction, les timelapses, les clips avant/après et les mosaïques de vidéo à vidéo.
</p>

<p align="center">
  <a href="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://pypi.org/project/mosavid/"><img alt="PyPI" src="https://img.shields.io/pypi/v/mosavid"></a>
  <img alt="Python 3.10 à 3.14" src="https://img.shields.io/badge/python-3.10%20to%203.14-blue">
  <img alt="Linux, macOS, Windows" src="https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey">
  <a href="../../LICENSE"><img alt="Licence MIT" src="https://img.shields.io/badge/license-MIT-green"></a>
</p>

<p align="center">
  <a href="../../README.md">English</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <b>Français</b> ·
  <a href="README.pt-BR.md">Português (Brasil)</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <img alt="La Grande Vague de Hokusai, reconstruite en spirale avec de petites œuvres d'art" src="../gifs/satisfying.gif">
</p>

<p align="center">
  <a href="#installation">Installation</a> ·
  <a href="#démarrage-rapide">Démarrage rapide</a> ·
  <a href="#commandes">Commandes</a> ·
  <a href="#apparence">Apparence</a> ·
  <a href="#vos-propres-tuiles">Vos propres tuiles</a> ·
  <a href="#python-api">Python API</a> ·
  <a href="#fonctionnement">Fonctionnement</a> ·
  <a href="#dépannage">Dépannage</a>
</p>

## Fonctionnalités

- **Six types de résultats :** images en mosaïque, vidéos de construction, timelapses, comparaisons, préréglages par plateforme et mosaïques de vidéo à vidéo
- **Prêt à l'emploi :** 800 œuvres d'art du domaine public sont fournies comme tuiles, ou utilisez vos propres images
- **Pensé pour le partage :** huit préréglages pour Shorts, Reels, TikTok, 1080p et 4K qui respectent toujours leur limite de durée
- **Maîtrise de l'apparence :** 6 animations de tuiles, 6 ordres de placement, 5 styles de comparaison, toutes les tailles de tuiles
- **Son :** une musique de fond répétée sur la durée de la vidéo, avec fondu d'entrée et de sortie, et un son discret pour chaque tuile posée
- **Sans déformation :** les images sont complétées par des bandes, recadrées ou étendues au format de la vidéo, mais pas étirées
- **Lisible partout :** des fichiers H.264 et AAC pour les navigateurs, les téléphones et les réseaux sociaux
- **Rien d'autre à installer :** ffmpeg est fourni avec le paquet

## Installation

mosavid nécessite Python 3.10 ou plus récent et fonctionne sous Linux, macOS et Windows.

```bash
pip install mosavid
```

Pour l'isoler de vos autres paquets, utilisez [pipx](https://pipx.pypa.io) :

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

Le répertoire courant est monté sous `/work`, les chemins d'entrée et de sortie sont donc relatifs à celui-ci.

</details>

<details>
<summary><strong>Depuis les sources</strong></summary>

```bash
git clone https://github.com/aliyilmazco/mosavid.git
cd mosavid
pip install -e ".[dev]"
```

</details>

## Démarrage rapide

```bash
# Pour se faire une idée : 8 secondes de vidéo en basse résolution, prêtes en une seconde environ
mosavid quick-test -i photo.jpg -o test.mp4

# Uniquement la mosaïque, sous forme d'image
mosavid image -i photo.jpg -o mosaic.png

# Une vidéo verticale pour les réseaux sociaux, avec les sons des tuiles et votre propre musique
mosavid preset -i photo.jpg --preset short --music song.mp3 -o short.mp4
```

Pas de photo sous la main ? La Grande Vague et la Joconde se trouvent dans [`examples/`](../../examples).

## Commandes

| Commande | Résultat |
|---------|--------|
| [`image`](#image) | Une mosaïque au format PNG ou JPEG |
| [`satisfying`](#satisfying) | Les tuiles se mettent en place une par une |
| [`timelapse`](#timelapse) | Une construction qui dure exactement le temps voulu |
| [`comparison`](#comparison) | L'original et la mosaïque dans une même vidéo |
| [`preset`](#preset) | Des réglages tout prêts pour une plateforme |
| [`video`](#video) | Chaque image d'une vidéo devient une mosaïque |
| `quick-test` | Un petit aperçu pour vérifier une image et ses tuiles |
| `list-options` | Tous les préréglages, résolutions, animations et ordres |

`mosavid <command> --help` affiche toutes les options avec leur valeur par défaut. Les résultats sont placés dans `data/`, sauf si vous indiquez `--output`.

### `image`

```bash
mosavid image -i photo.jpg -o mosaic.png --stride 10
```

![Mosaïque de La Grande Vague composée de petites œuvres d'art](../gifs/image.png)

`--aspect-ratio 16:9`, `9:16` ou `1:1` étend l'image à un autre format et remplit la nouvelle zone avec de la mosaïque.

### `satisfying`

```bash
mosavid satisfying -i photo.jpg -o build.mp4 \
  --stride 20 --tiles-per-second 200 --order spiral
```

| Option | Description | Par défaut |
|--------|-------------|---------|
| `--tiles-per-second`, `-t` | Vitesse de construction (de `0.1` à `1000`) | `5` |
| `--animation`, `-a` | Façon dont une tuile arrive, voir [Animations](#animations) | `drop_in` |
| `--order` | Quelle tuile vient ensuite, voir [Ordres de placement](#ordres-de-placement) | `row_by_row` |
| `--sound-effects` | Joue un son discret lorsque les tuiles se posent | non |
| `--easing`, `--no-easing` | Début et fin lents, ou vitesse constante | oui |
| `--fps` | Images par seconde (de 1 à 120) | `30` |

La durée prévue s'affiche avant le début du rendu. La vitesse par défaut est tranquille : une photo de 1500x1000 compte 15 000 tuiles de 10 pixels, soit 50 minutes de vidéo. Pour une vidéo plus courte, utilisez des tuiles plus grandes ou une vitesse plus élevée, ou laissez un [préréglage](#preset) choisir la vitesse.

### `timelapse`

```bash
mosavid timelapse -i photo.jpg -o timelapse.mp4 \
  --duration 15 --adaptive --order diagonal
```

![Timelapse de la mosaïque se construisant en diagonale](../gifs/timelapse.gif)

| Option | Description | Par défaut |
|--------|-------------|---------|
| `--duration`, `-d` | Durée de la vidéo en secondes | `30` |
| `--order` | Quelle tuile vient ensuite | `row_by_row` |
| `--adaptive` | Commence et finit lentement ; avec `--no-easing`, la vitesse ne fait qu'augmenter | non |

### `comparison`

```bash
mosavid comparison -i photo.jpg -o comparison.mp4 --style slider
```

![Un curseur se déplace entre l'image originale et la mosaïque](../gifs/comparison.gif)

| Option | Description | Par défaut |
|--------|-------------|---------|
| `--style` | `wipe`, `fade`, `slide`, `slider` ou `side_by_side` | `wipe` |
| `--hold-time` | Durée d'affichage de chaque image, en secondes | `3` |
| `--transition-time` | Durée du passage d'une image à l'autre, en secondes | `2` |

### `preset`

```bash
mosavid preset -i photo.jpg -o reel.mp4 --preset instagram_reel
```

<img align="right" width="200" alt="Vidéo verticale de la Joconde se construisant à partir du centre" src="../gifs/preset.gif">

| Préréglage | Vidéo | Durée | Animation, ordre |
|--------|-------|--------|------------------|
| `short` | 1080x1920 | de 15 à 60 s | `pop`, `random` |
| `instagram_reel` | 1080x1920 | de 15 à 90 s | `pop`, `center_out` |
| `tiktok` | 1080x1920 | de 10 à 60 s | `slide_in`, `random` |
| `standard` | 1920x1080 | de 1 à 3 min | `drop_in`, `row_by_row` |
| `satisfying` | 1920x1080 | de 3 à 10 min | `fade_in`, `spiral` |
| `timelapse` | 1920x1080 | de 30 à 60 s | `none`, `row_by_row` |
| `4k_showcase` | 3840x2160, 60 fps | de 2 à 5 min | `fade_in`, `row_by_row` |
| `quick_demo` | 1280x720 | de 5 à 30 s | `none`, `row_by_row` |

La vitesse s'adapte au nombre de tuiles, la vidéo respecte donc toujours cette durée. Tous les préréglages, sauf `timelapse` et `quick_demo`, ont des sons de tuiles.

<br clear="right">

### `video`

```bash
mosavid video -i clip.mp4 -o mosaic.mp4 --stride 12 --overlay-ratio 0.3
```

![Une mosaïque animée avec la vidéo originale dans le coin](../gifs/video.gif)

La fréquence d'images et le son de la vidéo d'entrée sont conservés. `--overlay-ratio` affiche l'original dans le coin, jusqu'à la moitié de la taille de l'image.

## Apparence

### Taille des tuiles

`--stride` est la taille d'une tuile, en pixels de l'image d'entrée. Les petites tuiles montrent plus de détails, les grandes laissent voir chaque œuvre.

![Le visage de la Joconde avec des tuiles de 8, 16 et 32 pixels](../gifs/strides.png)

### Animations

![Toutes les animations de tuiles côte à côte](../gifs/animations.gif)

`drop_in`, `fade_in`, `slide_in`, `pop`, `scale_up` et `rotate_in`, ici avec de grandes tuiles et au ralenti. `none` place les tuiles sans mouvement.

### Ordres de placement

![Tous les ordres de placement côte à côte](../gifs/orders.gif)

`row_by_row`, `column_by_column`, `random`, `spiral`, `center_out` et `diagonal`.

### Format de la vidéo

Une photo en paysage ne remplit pas une vidéo verticale. `--fit` détermine ce qui se passe :

![Une image en paysage dans une vidéo verticale : avec des bandes, recadrée et étendue](../gifs/fit.png)

| Valeur | Effet |
|-------|--------|
| `pad` | Montre l'image entière entre des bandes sombres. Valeur par défaut, sauf pour les préréglages |
| `crop` | Remplit la vidéo avec le centre de l'image. Valeur par défaut des préréglages |
| `extend` | Montre l'image entière et prolonge ses bords en mosaïque |

### Options communes

| Option | Description | Disponible dans |
|--------|-------------|--------------|
| `--input`, `-i` | Image ou vidéo d'entrée | toutes |
| `--output`, `-o` | Chemin de sortie : `.mp4`, `.mov`, `.m4v` ou `.mkv` pour les vidéos, `.png` ou `.jpg` pour les images | toutes |
| `--pool`, `-p` | Répertoire contenant vos propres tuiles | toutes |
| `--stride`, `-s` | Taille des tuiles en pixels, de 1 à 500 (par défaut : `10`) | toutes sauf `preset` et `quick-test` |
| `--resolution`, `-r` | Taille de la vidéo | `satisfying`, `timelapse`, `comparison` |
| `--fit` | Voir [Format de la vidéo](#format-de-la-vidéo) | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--music`, `-m` | Fichier de musique, répété sur la durée de la vidéo, avec fondu d'entrée et de sortie | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--title` | Texte au début de la vidéo | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--progress` | Barre de progression dans la vidéo, avec la vitesse et le temps restant | `satisfying`, `timelapse` |

**Résolutions :** `360p`, `480p`, `720p`, `1080p`, `1440p`, `4k`, `shorts` (1080x1920), `square` (1080x1080) et `auto`, qui suit la taille de la mosaïque sans dépasser la 4K.

`mosavid --quiet <command>` n'affiche que les erreurs, `mosavid --verbose <command>` affiche plus d'informations.

## Vos propres tuiles

```bash
mosavid image -i photo.jpg -o mosaic.png --pool path/to/your/images
```

Le répertoire doit contenir des fichiers `.jpg`, `.jpeg`, `.png` ou `.webp`. Ce qui fait une bonne collection :

- **Beaucoup de couleurs.** Chaque tuile est choisie selon sa couleur moyenne. Quelques centaines d'images, de très sombres à très claires, avec quelques couleurs vives, s'approchent de n'importe quelle photo.
- **Des images simples.** Entre 10 et 30 pixels, seules les formes marquées restent reconnaissables. Les tuiles sont des carrés découpés au centre, le sujet doit donc se trouver au milieu.

La collection fournie a été créée avec [`scripts/build_pool.py`](../../scripts/build_pool.py).

## Python API

La ligne de commande est une fine couche au-dessus de classes que vous pouvez utiliser directement :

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

Les images sont des tableaux NumPy dans l'ordre BGR d'OpenCV. Les modules internes peuvent encore changer entre versions mineures : figez la version si vous vous appuyez dessus.

## Fonctionnement

1. **Charger les tuiles.** Chaque image de la collection est recadrée en carré et mise à la taille des tuiles, puis sa couleur moyenne est enregistrée.
2. **Découper la photo.** La photo devient une grille de cellules de `--stride` pixels. Les pixels du bord qui ne remplissent pas une cellule entière sont ignorés.
3. **Associer.** Chaque cellule reçoit la tuile dont la couleur moyenne est la plus proche (distance euclidienne).
4. **Animer.** Les générateurs placent les tuiles au fil du temps sur une toile vierge. La dernière image de la construction est exactement la mosaïque fixe.
5. **Encoder.** Les images passent directement à ffmpeg, en H.264 avec des couleurs BT.709. La musique et les sons des tuiles y sont mixés, et seul un fichier complet apparaît à l'emplacement de sortie.

<details>
<summary><strong>Structure du projet</strong></summary>

```text
mosavid/
  cli.py         commandes et options
  media.py       lecture, encodage et audio avec ffmpeg
  core/          chargement des tuiles, correspondance des couleurs, mosaïque, formats d'image
  generators/    vidéos de construction, timelapses et comparaisons
  effects/       animations des tuiles, transitions, titres, barre de progression
  audio/         musique et sons des tuiles
  config/        préréglages, résolutions, valeurs par défaut
  tiles/         œuvres fournies et leurs crédits
scripts/         régénèrent la collection de tuiles et les images de cette page
tests/           tests
```

</details>

### Performances

Mesuré sur un Apple M6 avec l'[exemple en 1500x1000](../../examples/great-wave.jpg) :

| Commande | Temps |
|---------|------|
| `image`, 15 000 tuiles | 0,5 s |
| `quick-test`, 8 s de vidéo | 0,6 s |
| `timelapse --duration 15` en 1080p | 3 s |
| `timelapse --duration 15` en 4K | 12 s |
| `preset short`, 60 s de vidéo | 7 s |
| `video`, 5 s en 1080p à 30 fps | 21 s |

## Dépannage

<details>
<summary><strong>La vidéo est très longue</strong></summary>

La durée d'une vidéo `satisfying` est le nombre de tuiles divisé par `--tiles-per-second`. Augmentez `--stride` ou `--tiles-per-second`, ou utilisez `timelapse --duration` ou un `preset`, qui gardent une durée fixe.

</details>

<details>
<summary><strong>La même tuile revient sans cesse</strong></summary>

Une zone uniforme, comme un ciel dégagé, n'a qu'une couleur, et la tuile la plus proche est toujours la même. Une collection avec plus d'images proches de cette couleur apporte de la variété.

</details>

<details>
<summary><strong>Les couleurs paraissent ternes ou fausses</strong></summary>

La collection n'a aucune tuile proche des couleurs manquantes. Ajoutez des images aux couleurs vives, ou des images très sombres ou très claires.

</details>

<details>
<summary><strong>La mosaïque est difficile à reconnaître</strong></summary>

Les tuiles sont trop grandes pour l'image. Réduisez `--stride` ou partez d'une photo plus grande. En règle générale, il faut au moins 80 tuiles sur le côté le plus long pour reconnaître un visage.

</details>

<details>
<summary><strong>Erreur « Unknown file type »</strong></summary>

Le chemin de sortie détermine le format. Utilisez `.mp4`, `.mov`, `.m4v` ou `.mkv` pour les vidéos, et `.png` ou `.jpg` pour les images.

</details>

<details>
<summary><strong>Des lettres manquent dans les titres</strong></summary>

Le titre a besoin d'une police installée qui contient ses lettres. Sous Linux, installez-en une avec `apt install fonts-dejavu-core`, ou avec `apt install fonts-noto-cjk` pour le chinois, le japonais et le coréen. L'image Docker contient DejaVu Sans.

</details>

Un autre problème ? [Ouvrez une issue](https://github.com/aliyilmazco/mosavid/issues/new/choose).

## Contribuer

Les rapports de bug, les idées et les pull requests sont les bienvenus. [CONTRIBUTING.md](../../CONTRIBUTING.md) explique l'installation et les vérifications, et [CHANGELOG.md](../../CHANGELOG.md) liste les changements de chaque version.

## Crédits des images

Toutes les images montrent des œuvres du domaine public.

- **Tuiles :** 800 œuvres de l'[Art Institute of Chicago](https://www.artic.edu/open-access/open-access-images), publiées sous [CC0](https://creativecommons.org/publicdomain/zero/1.0/) et listées avec titre, artiste et lien dans [CREDITS.csv](../../mosavid/tiles/CREDITS.csv)
- **La Grande Vague** de Katsushika Hokusai : [The Metropolitan Museum of Art](https://www.metmuseum.org/art/collection/search/45434), CC0
- **La Joconde** de Léonard de Vinci : [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Mona_Lisa,_by_Leonardo_da_Vinci,_from_C2RMF_retouched.jpg), domaine public

## Licence

[MIT](../../LICENSE)
