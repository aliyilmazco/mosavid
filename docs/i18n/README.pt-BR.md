<h1 align="center">mosavid</h1>

<p align="center">
  <strong>Reconstrua uma foto com centenas de pequenas obras de arte e veja tudo acontecer em vídeo.</strong><br>
  Uma ferramenta de linha de comando para fotomosaicos, vídeos de construção, timelapses, clipes de antes e depois e mosaicos de vídeo para vídeo.
</p>

<p align="center">
  <a href="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://pypi.org/project/mosavid/"><img alt="PyPI" src="https://img.shields.io/pypi/v/mosavid"></a>
  <img alt="Python 3.10 a 3.14" src="https://img.shields.io/badge/python-3.10%20to%203.14-blue">
  <img alt="Linux, macOS, Windows" src="https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey">
  <a href="../../LICENSE"><img alt="Licença MIT" src="https://img.shields.io/badge/license-MIT-green"></a>
</p>

<p align="center">
  <a href="../../README.md">English</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.fr.md">Français</a> ·
  <b>Português (Brasil)</b> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <img alt="A Grande Onda de Hokusai reconstruída em espiral com pequenas obras de arte" src="../gifs/satisfying.gif">
</p>

<p align="center">
  <a href="#instalação">Instalação</a> ·
  <a href="#início-rápido">Início rápido</a> ·
  <a href="#comandos">Comandos</a> ·
  <a href="#aparência">Aparência</a> ·
  <a href="#suas-próprias-peças">Suas próprias peças</a> ·
  <a href="#python-api">Python API</a> ·
  <a href="#como-funciona">Como funciona</a> ·
  <a href="#solução-de-problemas">Solução de problemas</a>
</p>

## Recursos

- **Seis tipos de resultado:** imagens em mosaico, vídeos de construção, timelapses, comparações, predefinições para plataformas e mosaicos de vídeo para vídeo
- **Pronto para usar:** 800 obras de arte em domínio público já vêm como peças, ou use suas próprias imagens
- **Feito para compartilhar:** oito predefinições para Shorts, Reels, TikTok, 1080p e 4K que sempre respeitam o limite de duração
- **Controle do visual:** 6 animações de peças, 6 ordens de posicionamento, 5 estilos de comparação e qualquer tamanho de peça
- **Som:** música de fundo repetida e com fade para se ajustar ao vídeo, e um som suave para cada peça colocada
- **Sem distorção:** as imagens recebem bordas, são cortadas ou estendidas para o formato do vídeo, mas nunca esticadas
- **Funciona em qualquer lugar:** arquivos H.264 e AAC para navegadores, celulares e redes sociais
- **Nada mais para instalar:** o ffmpeg vem com o pacote

## Instalação

O mosavid precisa do Python 3.10 ou mais recente e funciona no Linux, macOS e Windows.

```bash
pip install mosavid
```

Para mantê-lo separado dos seus outros pacotes, use o [pipx](https://pipx.pypa.io):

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

O diretório atual é montado como `/work`, então os caminhos de entrada e saída são relativos a ele.

</details>

<details>
<summary><strong>A partir do código-fonte</strong></summary>

```bash
git clone https://github.com/aliyilmazco/mosavid.git
cd mosavid
pip install -e ".[dev]"
```

</details>

## Início rápido

```bash
# Para ver se você gosta: 8 segundos de vídeo em baixa resolução, prontos em cerca de um segundo
mosavid quick-test -i photo.jpg -o test.mp4

# Só o mosaico, como imagem
mosavid image -i photo.jpg -o mosaic.png

# Um vídeo vertical para redes sociais, com sons de peças e sua própria música
mosavid preset -i photo.jpg --preset short --music song.mp3 -o short.mp4
```

Sem uma foto à mão? A Grande Onda e a Mona Lisa estão em [`examples/`](../../examples).

## Comandos

| Comando | Resultado |
|---------|--------|
| [`image`](#image) | Um mosaico em PNG ou JPEG |
| [`satisfying`](#satisfying) | As peças se encaixam uma a uma |
| [`timelapse`](#timelapse) | Uma construção que dura exatamente o tempo que você definir |
| [`comparison`](#comparison) | O original e o mosaico em um só vídeo |
| [`preset`](#preset) | Configurações prontas para uma plataforma |
| [`video`](#video) | Cada quadro de um vídeo vira um mosaico |
| `quick-test` | Uma pequena prévia para testar uma imagem e suas peças |
| `list-options` | Todas as predefinições, resoluções, animações e ordens |

`mosavid <command> --help` mostra todas as opções com seus valores padrão. Os resultados vão para `data/`, a menos que você informe `--output`.

### `image`

```bash
mosavid image -i photo.jpg -o mosaic.png --stride 10
```

![Mosaico da Grande Onda feito de pequenas obras de arte](../gifs/image.png)

`--aspect-ratio 16:9`, `9:16` ou `1:1` estende a imagem para outro formato e preenche a nova área com mosaico.

### `satisfying`

```bash
mosavid satisfying -i photo.jpg -o build.mp4 \
  --stride 20 --tiles-per-second 200 --order spiral
```

| Opção | Descrição | Padrão |
|--------|-------------|---------|
| `--tiles-per-second`, `-t` | Velocidade da construção (de `0.1` a `1000`) | `5` |
| `--animation`, `-a` | Como cada peça chega, veja [Animações](#animações) | `drop_in` |
| `--order` | Qual peça vem a seguir, veja [Ordens de posicionamento](#ordens-de-posicionamento) | `row_by_row` |
| `--sound-effects` | Toca um som suave quando as peças se encaixam | não |
| `--easing`, `--no-easing` | Início e fim lentos, ou velocidade constante | sim |
| `--fps` | Quadros por segundo (de 1 a 120) | `30` |

A duração prevista aparece antes do início da renderização. A velocidade padrão é tranquila: uma foto de 1500x1000 tem 15.000 peças de 10 pixels, o que dá 50 minutos de vídeo. Para um vídeo mais curto, use peças maiores ou mais velocidade, ou deixe uma [predefinição](#preset) escolher a velocidade.

### `timelapse`

```bash
mosavid timelapse -i photo.jpg -o timelapse.mp4 \
  --duration 15 --adaptive --order diagonal
```

![Timelapse do mosaico sendo construído na diagonal](../gifs/timelapse.gif)

| Opção | Descrição | Padrão |
|--------|-------------|---------|
| `--duration`, `-d` | Duração do vídeo em segundos | `30` |
| `--order` | Qual peça vem a seguir | `row_by_row` |
| `--adaptive` | Começa e termina devagar; com `--no-easing`, só acelera | não |

### `comparison`

```bash
mosavid comparison -i photo.jpg -o comparison.mp4 --style slider
```

![Um controle deslizante se movendo entre a imagem original e o mosaico](../gifs/comparison.gif)

| Opção | Descrição | Padrão |
|--------|-------------|---------|
| `--style` | `wipe`, `fade`, `slide`, `slider` ou `side_by_side` | `wipe` |
| `--hold-time` | Segundos em que cada imagem é exibida | `3` |
| `--transition-time` | Segundos da passagem de uma imagem para a outra | `2` |

### `preset`

```bash
mosavid preset -i photo.jpg -o reel.mp4 --preset instagram_reel
```

<img align="right" width="200" alt="Vídeo vertical da Mona Lisa sendo construída a partir do centro" src="../gifs/preset.gif">

| Predefinição | Vídeo | Duração | Animação, ordem |
|--------|-------|--------|------------------|
| `short` | 1080x1920 | de 15 a 60 s | `pop`, `random` |
| `instagram_reel` | 1080x1920 | de 15 a 90 s | `pop`, `center_out` |
| `tiktok` | 1080x1920 | de 10 a 60 s | `slide_in`, `random` |
| `standard` | 1920x1080 | de 1 a 3 min | `drop_in`, `row_by_row` |
| `satisfying` | 1920x1080 | de 3 a 10 min | `fade_in`, `spiral` |
| `timelapse` | 1920x1080 | de 30 a 60 s | `none`, `row_by_row` |
| `4k_showcase` | 3840x2160, 60 fps | de 2 a 5 min | `fade_in`, `row_by_row` |
| `quick_demo` | 1280x720 | de 5 a 30 s | `none`, `row_by_row` |

A velocidade se adapta ao número de peças, então o vídeo sempre fica dentro dessa duração. Todas as predefinições, exceto `timelapse` e `quick_demo`, têm sons de peças.

<br clear="right">

### `video`

```bash
mosavid video -i clip.mp4 -o mosaic.mp4 --stride 12 --overlay-ratio 0.3
```

![Um mosaico em movimento com o vídeo original no canto](../gifs/video.gif)

A taxa de quadros e o som do vídeo de entrada são mantidos. `--overlay-ratio` mostra o original no canto, com até metade do tamanho do quadro.

## Aparência

### Tamanho das peças

`--stride` é o tamanho de uma peça em pixels da imagem de entrada. Peças pequenas mostram mais detalhes; nas grandes, dá para ver cada obra de arte.

![O rosto da Mona Lisa com peças de 8, 16 e 32 pixels](../gifs/strides.png)

### Animações

![Todas as animações de peças lado a lado](../gifs/animations.gif)

`drop_in`, `fade_in`, `slide_in`, `pop`, `scale_up` e `rotate_in`, aqui com peças grandes e em câmera lenta. `none` coloca as peças sem movimento.

### Ordens de posicionamento

![Todas as ordens de posicionamento lado a lado](../gifs/orders.gif)

`row_by_row`, `column_by_column`, `random`, `spiral`, `center_out` e `diagonal`.

### Formato do vídeo

Uma foto na horizontal não preenche um vídeo vertical. `--fit` define o que acontece:

![Uma imagem horizontal em um vídeo vertical: com faixas, cortada e estendida](../gifs/fit.png)

| Valor | Efeito |
|-------|--------|
| `pad` | Mostra a imagem inteira entre faixas escuras. É o padrão, exceto nas predefinições |
| `crop` | Preenche o quadro com o centro da imagem. É o padrão nas predefinições |
| `extend` | Mostra a imagem inteira e continua suas bordas como mosaico |

### Opções comuns

| Opção | Descrição | Disponível em |
|--------|-------------|--------------|
| `--input`, `-i` | Imagem ou vídeo de entrada | todos |
| `--output`, `-o` | Caminho de saída: `.mp4`, `.mov`, `.m4v` ou `.mkv` para vídeos, `.png` ou `.jpg` para imagens | todos |
| `--pool`, `-p` | Diretório com suas próprias peças | todos |
| `--stride`, `-s` | Tamanho da peça em pixels, de 1 a 500 (padrão: `10`) | todos, exceto `preset` e `quick-test` |
| `--resolution`, `-r` | Tamanho do vídeo | `satisfying`, `timelapse`, `comparison` |
| `--fit` | Veja [Formato do vídeo](#formato-do-vídeo) | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--music`, `-m` | Arquivo de música, repetido até a duração do vídeo, com fade no início e no fim | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--title` | Texto no início do vídeo | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--progress` | Barra de progresso dentro do vídeo, com a velocidade e o tempo restante | `satisfying`, `timelapse` |

**Resoluções:** `360p`, `480p`, `720p`, `1080p`, `1440p`, `4k`, `shorts` (1080x1920), `square` (1080x1080) e `auto`, que acompanha o tamanho do mosaico e para em 4K.

`mosavid --quiet <command>` mostra só os erros; `mosavid --verbose <command>` mostra mais informações.

## Suas próprias peças

```bash
mosavid image -i photo.jpg -o mosaic.png --pool path/to/your/images
```

O diretório precisa ter arquivos `.jpg`, `.jpeg`, `.png` ou `.webp`. O que faz uma boa coleção:

- **Muitas cores.** Cada peça é escolhida pela sua cor média. Algumas centenas de imagens, das muito escuras às muito claras, com algumas cores fortes, chegam perto de qualquer foto.
- **Imagens simples.** Com 10 a 30 pixels, só formas marcantes continuam reconhecíveis. As peças são quadrados cortados do centro, então o assunto deve ficar no meio.

A coleção incluída foi criada com [`scripts/build_pool.py`](../../scripts/build_pool.py).

## Python API

A linha de comando é uma camada fina sobre classes que você pode usar diretamente:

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

As imagens são arrays NumPy na ordem BGR do OpenCV. Os módulos internos ainda podem mudar entre versões menores, então fixe a versão se for desenvolver em cima deles.

## Como funciona

1. **Carregar as peças.** Cada imagem da coleção é cortada em um quadrado e redimensionada para o tamanho da peça, e sua cor média é guardada.
2. **Dividir a foto.** A foto vira uma grade de células de `--stride` pixels. Os pixels da borda que não preenchem uma célula inteira são descartados.
3. **Combinar.** Cada célula recebe a peça com a cor média mais próxima (distância euclidiana).
4. **Animar.** Os geradores colocam as peças ao longo do tempo em uma tela limpa. O último quadro da construção é exatamente o mosaico estático.
5. **Codificar.** Os quadros vão direto para o ffmpeg como H.264 com cores BT.709. A música e os sons das peças são mixados, e só um arquivo completo aparece no caminho de saída.

<details>
<summary><strong>Estrutura do projeto</strong></summary>

```text
mosavid/
  cli.py         comandos e opções
  media.py       leitura, codificação e áudio com ffmpeg
  core/          carregamento das peças, combinação de cores, mosaico, formatos de imagem
  generators/    vídeos de construção, timelapse e comparação
  effects/       animações das peças, transições, títulos, barra de progresso
  audio/         música e sons das peças
  config/        predefinições, resoluções, valores padrão
  tiles/         obras incluídas e seus créditos
scripts/         recriam a coleção de peças e as imagens desta página
tests/           testes
```

</details>

### Velocidade

Medido em um Apple M6 com o [exemplo de 1500x1000](../../examples/great-wave.jpg):

| Comando | Tempo |
|---------|------|
| `image`, 15.000 peças | 0,5 s |
| `quick-test`, 8 s de vídeo | 0,6 s |
| `timelapse --duration 15` em 1080p | 3 s |
| `timelapse --duration 15` em 4K | 12 s |
| `preset short`, 60 s de vídeo | 7 s |
| `video`, 5 s em 1080p e 30 fps | 21 s |

## Solução de problemas

<details>
<summary><strong>O vídeo ficou muito longo</strong></summary>

A duração de um vídeo `satisfying` é o número de peças dividido por `--tiles-per-second`. Aumente `--stride` ou `--tiles-per-second`, ou use `timelapse --duration` ou um `preset`, que mantêm uma duração fixa.

</details>

<details>
<summary><strong>A mesma peça aparece várias vezes</strong></summary>

Uma área uniforme, como um céu limpo, tem uma só cor, e a peça mais próxima é sempre a mesma. Uma coleção com mais imagens próximas dessa cor traz mais variedade.

</details>

<details>
<summary><strong>As cores parecem apagadas ou erradas</strong></summary>

A coleção não tem nenhuma peça próxima das cores que faltam. Adicione imagens com cores fortes, ou imagens muito escuras ou muito claras.

</details>

<details>
<summary><strong>É difícil reconhecer o mosaico</strong></summary>

As peças são grandes demais para a imagem. Diminua `--stride` ou comece com uma foto maior. Como regra geral, são necessárias pelo menos 80 peças no lado maior para reconhecer um rosto.

</details>

<details>
<summary><strong>Erro "Unknown file type"</strong></summary>

O caminho de saída define o formato. Use `.mp4`, `.mov`, `.m4v` ou `.mkv` para vídeos, e `.png` ou `.jpg` para imagens.

</details>

<details>
<summary><strong>Faltam letras nos títulos</strong></summary>

O título precisa de uma fonte instalada que tenha suas letras. No Linux, instale uma com `apt install fonts-dejavu-core`, ou com `apt install fonts-noto-cjk` para chinês, japonês e coreano. A imagem do Docker traz a DejaVu Sans.

</details>

Outro problema? [Abra uma issue](https://github.com/aliyilmazco/mosavid/issues/new/choose).

## Como contribuir

Relatos de bugs, ideias e pull requests são bem-vindos. O [CONTRIBUTING.md](../../CONTRIBUTING.md) explica a preparação e as verificações, e o [CHANGELOG.md](../../CHANGELOG.md) lista o que mudou em cada versão.

## Créditos das imagens

Todas as imagens mostram obras em domínio público.

- **Peças:** 800 obras do [Art Institute of Chicago](https://www.artic.edu/open-access/open-access-images), publicadas sob [CC0](https://creativecommons.org/publicdomain/zero/1.0/) e listadas com título, artista e link em [CREDITS.csv](../../mosavid/tiles/CREDITS.csv)
- **A Grande Onda**, de Katsushika Hokusai: [The Metropolitan Museum of Art](https://www.metmuseum.org/art/collection/search/45434), CC0
- **Mona Lisa**, de Leonardo da Vinci: [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Mona_Lisa,_by_Leonardo_da_Vinci,_from_C2RMF_retouched.jpg), domínio público

## Licença

[MIT](../../LICENSE)
