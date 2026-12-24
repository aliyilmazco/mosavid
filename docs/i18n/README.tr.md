<h1 align="center">mosavid</h1>

<p align="center">
  <strong>Bir fotoğrafı yüzlerce küçük sanat eserinden yeniden kurun ve oluşumunu video olarak izleyin.</strong><br>
  Fotomozaik görseller, oluşum videoları, hızlandırılmış videolar, önce ve sonra klipleri ve videodan videoya mozaikler için bir komut satırı aracı.
</p>

<p align="center">
  <a href="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/aliyilmazco/mosavid/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://pypi.org/project/mosavid/"><img alt="PyPI" src="https://img.shields.io/pypi/v/mosavid"></a>
  <img alt="Python 3.10–3.14" src="https://img.shields.io/badge/python-3.10%20to%203.14-blue">
  <img alt="Linux, macOS, Windows" src="https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey">
  <a href="../../LICENSE"><img alt="MIT lisansı" src="https://img.shields.io/badge/license-MIT-green"></a>
</p>

<p align="center">
  <a href="../../README.md">English</a> ·
  <b>Türkçe</b> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.pt-BR.md">Português (Brasil)</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <img alt="Hokusai'nin Büyük Dalga'sı, küçük sanat eserlerinden sarmal biçimde yeniden oluşuyor" src="../gifs/satisfying.gif">
</p>

<p align="center">
  <a href="#kurulum">Kurulum</a> ·
  <a href="#hızlı-başlangıç">Hızlı başlangıç</a> ·
  <a href="#komutlar">Komutlar</a> ·
  <a href="#görünüm">Görünüm</a> ·
  <a href="#kendi-karolarınız">Kendi karolarınız</a> ·
  <a href="#python-api">Python API</a> ·
  <a href="#nasıl-çalışır">Nasıl çalışır</a> ·
  <a href="#sorun-giderme">Sorun giderme</a>
</p>

## Özellikler

- **Altı çeşit çıktı:** mozaik görseller, oluşum videoları, hızlandırılmış videolar, karşılaştırmalar, platforma özel hazır ayarlar ve videodan videoya mozaikler
- **Kullanıma hazır:** karo olarak kamu malı 800 sanat eseri paketle gelir, isterseniz kendi görsellerinizi kullanırsınız
- **Paylaşmaya uygun:** Shorts, Reels, TikTok, 1080p ve 4K için süre sınırını hiç aşmayan sekiz hazır ayar
- **Görünüm sizin elinizde:** 6 karo animasyonu, 6 yerleştirme sırası, 5 karşılaştırma stili, istediğiniz karo boyutu
- **Ses:** videonun süresine göre tekrarlanan ve yumuşakça başlayıp biten arka plan müziği, yerleşen her karo için hafif bir ses
- **Görüntü bozulmaz:** görseller video şekline göre kenar boşluğuyla tamamlanır, kırpılır veya genişletilir, ama esnetilmez
- **Her yerde oynar:** tarayıcılar, telefonlar ve sosyal medya uygulamaları için H.264 ve AAC dosyaları
- **Başka kurulum gerekmez:** ffmpeg paketle birlikte gelir

## Kurulum

mosavid, Python 3.10 veya üstünü gerektirir; Linux, macOS ve Windows'ta çalışır.

```bash
pip install mosavid
```

Diğer paketlerinizden ayrı tutmak için [pipx](https://pipx.pypa.io) kullanın:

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

Bulunduğunuz klasör `/work` olarak bağlanır, bu yüzden girdi ve çıktı yolları bu klasöre göredir.

</details>

<details>
<summary><strong>Kaynak koddan</strong></summary>

```bash
git clone https://github.com/aliyilmazco/mosavid.git
cd mosavid
pip install -e ".[dev]"
```

</details>

## Hızlı başlangıç

```bash
# Deneyin: 8 saniyelik düşük çözünürlüklü video, yaklaşık bir saniyede hazır
mosavid quick-test -i photo.jpg -o test.mp4

# Yalnızca mozaik, görsel olarak
mosavid image -i photo.jpg -o mosaic.png

# Sosyal medya için dikey video, karo sesleri ve kendi müziğinizle
mosavid preset -i photo.jpg --preset short --music song.mp3 -o short.mp4
```

Elinizde fotoğraf yok mu? Büyük Dalga ve Mona Lisa [`examples/`](../../examples) klasöründe.

## Komutlar

| Komut | Sonuç |
|---------|--------|
| [`image`](#image) | PNG veya JPEG olarak mozaik |
| [`satisfying`](#satisfying) | Karolar tek tek yerine oturur |
| [`timelapse`](#timelapse) | Tam istediğiniz sürede tamamlanan bir oluşum videosu |
| [`comparison`](#comparison) | Özgün görsel ve mozaik aynı videoda |
| [`preset`](#preset) | Bir platform için hazır ayarlar |
| [`video`](#video) | Videonun her karesi mozaiğe dönüşür |
| `quick-test` | Görseli ve karoları denemek için küçük bir önizleme |
| `list-options` | Tüm hazır ayarlar, çözünürlükler, animasyonlar ve sıralar |

`mosavid <command> --help` her seçeneği varsayılan değeriyle listeler. `--output` vermezseniz sonuçlar `data/` klasörüne yazılır.

### `image`

```bash
mosavid image -i photo.jpg -o mosaic.png --stride 10
```

![Büyük Dalga'nın küçük sanat eserlerinden oluşan mozaiği](../gifs/image.png)

`--aspect-ratio 16:9`, `9:16` veya `1:1` görseli başka bir şekle genişletir ve yeni alanı mozaikle doldurur.

### `satisfying`

```bash
mosavid satisfying -i photo.jpg -o build.mp4 \
  --stride 20 --tiles-per-second 200 --order spiral
```

| Seçenek | Açıklama | Varsayılan |
|--------|-------------|---------|
| `--tiles-per-second`, `-t` | Oluşum hızı (`0.1`–`1000`) | `5` |
| `--animation`, `-a` | Karonun nasıl geldiği, bkz. [Animasyonlar](#animasyonlar) | `drop_in` |
| `--order` | Sıradaki karonun hangisi olduğu, bkz. [Yerleştirme sıraları](#yerleştirme-sıraları) | `row_by_row` |
| `--sound-effects` | Karolar yerine oturunca hafif bir ses çalar | kapalı |
| `--easing`, `--no-easing` | Yavaş başlangıç ve bitiş ya da sabit hız | açık |
| `--fps` | Saniyedeki kare sayısı (1–120) | `30` |

Beklenen süre, işlem başlamadan önce ekrana yazılır. Varsayılan hız sakindir: 1500x1000 boyutundaki bir fotoğrafta 10 piksellik 15.000 karo vardır, bu da 50 dakikalık video demektir. Daha kısa bir video için daha büyük karolar veya daha yüksek bir hız kullanın ya da hızı bir [hazır ayara](#preset) bırakın.

### `timelapse`

```bash
mosavid timelapse -i photo.jpg -o timelapse.mp4 \
  --duration 15 --adaptive --order diagonal
```

![Mozaiğin çapraz olarak oluştuğu hızlandırılmış video](../gifs/timelapse.gif)

| Seçenek | Açıklama | Varsayılan |
|--------|-------------|---------|
| `--duration`, `-d` | Videonun saniye cinsinden süresi | `30` |
| `--order` | Sıradaki karonun hangisi olduğu | `row_by_row` |
| `--adaptive` | Yavaş başlar ve yavaş biter; `--no-easing` ile yalnızca hızlanır | kapalı |

### `comparison`

```bash
mosavid comparison -i photo.jpg -o comparison.mp4 --style slider
```

![Özgün resim ile mozaik arasında hareket eden bir kaydırıcı](../gifs/comparison.gif)

| Seçenek | Açıklama | Varsayılan |
|--------|-------------|---------|
| `--style` | `wipe`, `fade`, `slide`, `slider` veya `side_by_side` | `wipe` |
| `--hold-time` | Her görselin ekranda kaldığı süre (saniye) | `3` |
| `--transition-time` | Bir görselden diğerine geçiş süresi (saniye) | `2` |

### `preset`

```bash
mosavid preset -i photo.jpg -o reel.mp4 --preset instagram_reel
```

<img align="right" width="200" alt="Mona Lisa'nın ortadan başlayarak oluştuğu dikey video" src="../gifs/preset.gif">

| Hazır ayar | Video | Süre | Animasyon, sıra |
|--------|-------|--------|------------------|
| `short` | 1080x1920 | 15–60 sn | `pop`, `random` |
| `instagram_reel` | 1080x1920 | 15–90 sn | `pop`, `center_out` |
| `tiktok` | 1080x1920 | 10–60 sn | `slide_in`, `random` |
| `standard` | 1920x1080 | 1–3 dk | `drop_in`, `row_by_row` |
| `satisfying` | 1920x1080 | 3–10 dk | `fade_in`, `spiral` |
| `timelapse` | 1920x1080 | 30–60 sn | `none`, `row_by_row` |
| `4k_showcase` | 3840x2160, 60 fps | 2–5 dk | `fade_in`, `row_by_row` |
| `quick_demo` | 1280x720 | 5–30 sn | `none`, `row_by_row` |

Hız karo sayısına göre ayarlanır, böylece video her zaman bu sürenin içinde kalır. `timelapse` ve `quick_demo` dışındaki tüm hazır ayarlarda karo sesi vardır.

<br clear="right">

### `video`

```bash
mosavid video -i clip.mp4 -o mosaic.mp4 --stride 12 --overlay-ratio 0.3
```

![Köşesinde özgün videonun göründüğü hareketli mozaik](../gifs/video.gif)

Girdi videosunun kare hızı ve sesi korunur. `--overlay-ratio`, özgün videoyu köşede en fazla karenin yarısı büyüklüğünde gösterir.

## Görünüm

### Karo boyutu

`--stride`, bir karonun girdi görselindeki piksel cinsinden boyutudur. Küçük karolar daha fazla ayrıntı gösterir, büyük karolarda ise eserler tek tek seçilir.

![Mona Lisa'nın yüzü 8, 16 ve 32 piksellik karolarla](../gifs/strides.png)

### Animasyonlar

![Tüm karo animasyonları yan yana](../gifs/animations.gif)

`drop_in`, `fade_in`, `slide_in`, `pop`, `scale_up` ve `rotate_in`; burada büyük karolarla ve ağır çekimde gösteriliyor. `none` karoları hareketsiz yerleştirir.

### Yerleştirme sıraları

![Tüm yerleştirme sıraları yan yana](../gifs/orders.gif)

`row_by_row`, `column_by_column`, `random`, `spiral`, `center_out` ve `diagonal`.

### Video şekli

Yatay bir fotoğraf dikey bir videoyu doldurmaz. Ne olacağını `--fit` belirler:

![Dikey videoda yatay bir resim: kenar boşluklu, kırpılmış ve genişletilmiş](../gifs/fit.png)

| Değer | Etki |
|-------|--------|
| `pad` | Görselin tamamını koyu şeritler arasında gösterir. Hazır ayarlar dışında varsayılan budur |
| `crop` | Kareyi görselin ortasıyla doldurur. Hazır ayarlarda varsayılan budur |
| `extend` | Görselin tamamını gösterir ve kenarlarını mozaik olarak sürdürür |

### Ortak seçenekler

| Seçenek | Açıklama | Kullanıldığı komutlar |
|--------|-------------|--------------|
| `--input`, `-i` | Girdi görseli veya videosu | tümü |
| `--output`, `-o` | Çıktı yolu: videolar için `.mp4`, `.mov`, `.m4v` veya `.mkv`, görseller için `.png` veya `.jpg` | tümü |
| `--pool`, `-p` | Kendi karolarınızın bulunduğu klasör | tümü |
| `--stride`, `-s` | Piksel cinsinden karo boyutu, 1–500 (varsayılan `10`) | `preset` ve `quick-test` dışında tümü |
| `--resolution`, `-r` | Videonun boyutu | `satisfying`, `timelapse`, `comparison` |
| `--fit` | Bkz. [Video şekli](#video-şekli) | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--music`, `-m` | Müzik dosyası; videonun süresine göre tekrarlanır, yumuşakça başlar ve biter | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--title` | Videonun başında görünen metin | `satisfying`, `timelapse`, `comparison`, `preset` |
| `--progress` | Videonun içinde hızı ve kalan süreyi gösteren ilerleme çubuğu | `satisfying`, `timelapse` |

**Çözünürlükler:** `360p`, `480p`, `720p`, `1080p`, `1440p`, `4k`, `shorts` (1080x1920), `square` (1080x1080) ve mozaiğin boyutunu izleyip en fazla 4K'ya çıkan `auto`.

`mosavid --quiet <command>` yalnızca hataları, `mosavid --verbose <command>` daha fazla ayrıntı gösterir.

## Kendi karolarınız

```bash
mosavid image -i photo.jpg -o mosaic.png --pool path/to/your/images
```

Klasörde `.jpg`, `.jpeg`, `.png` veya `.webp` dosyaları olmalıdır. İyi bir koleksiyon şöyle olur:

- **Çok renkli.** Her karo ortalama rengine göre seçilir. Çok koyudan çok açığa uzanan ve birkaç canlı renk de içeren birkaç yüz görsel, her fotoğrafa yaklaşır.
- **Sade görseller.** 10–30 pikselde yalnızca belirgin şekiller seçilebilir. Karolar görselin ortasından kesilen karelerdir, bu yüzden asıl konu ortada olmalıdır.

Paketteki koleksiyon [`scripts/build_pool.py`](../../scripts/build_pool.py) ile hazırlandı.

## Python API

Komut satırı, doğrudan kullanabileceğiniz sınıfların üzerinde ince bir katmandır:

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

Görseller, OpenCV'nin BGR sırasındaki NumPy dizileridir. İç modüller alt sürümler arasında hâlâ değişebilir; üzerlerine bir şey geliştiriyorsanız sürümü sabitleyin.

## Nasıl çalışır

1. **Karoları yükler.** Havuzdaki her görsel kare olacak biçimde kırpılır, karo boyutuna getirilir ve ortalama rengi saklanır.
2. **Fotoğrafı böler.** Fotoğraf, `--stride` piksellik hücrelerden oluşan bir ızgaraya dönüşür. Tam bir hücreyi doldurmayan kenar pikselleri atılır.
3. **Eşleştirir.** Her hücreye, ortalama rengi en yakın olan karo verilir (Öklid uzaklığı).
4. **Canlandırır.** Üreteçler karoları zaman içinde temiz bir tuvale yerleştirir. Oluşumun son karesi, durağan mozaikle birebir aynıdır.
5. **Kodlar.** Kareler, BT.709 renkleriyle H.264 olarak kodlanmak üzere doğrudan ffmpeg'e gider. Müzik ve karo sesleri eklenir; çıktı yolunda yalnızca tamamlanmış dosya görünür.

<details>
<summary><strong>Proje yapısı</strong></summary>

```text
mosavid/
  cli.py         komutlar ve seçenekler
  media.py       ffmpeg ile okuma, kodlama ve ses
  core/          karo yükleme, renk eşleştirme, mozaik, görsel şekilleri
  generators/    oluşum, hızlandırılmış ve karşılaştırma videoları
  effects/       karo animasyonları, geçişler, başlıklar, ilerleme çubuğu
  audio/         müzik ve karo sesleri
  config/        hazır ayarlar, çözünürlükler, varsayılanlar
  tiles/         paketle gelen eserler ve künyeleri
scripts/         karo koleksiyonunu ve bu sayfanın görsellerini yeniden üretir
tests/           testler
```

</details>

### Hız

Apple M6 üzerinde [1500x1000 boyutundaki örnekle](../../examples/great-wave.jpg) ölçüldü:

| Komut | Süre |
|---------|------|
| `image`, 15.000 karo | 0,5 sn |
| `quick-test`, 8 sn video | 0,6 sn |
| `timelapse --duration 15`, 1080p | 3 sn |
| `timelapse --duration 15`, 4K | 12 sn |
| `preset short`, 60 sn video | 7 sn |
| `video`, 5 sn, 1080p ve 30 fps | 21 sn |

## Sorun giderme

<details>
<summary><strong>Video çok uzun</strong></summary>

Bir `satisfying` videosunun süresi, karo sayısının `--tiles-per-second` değerine bölümüdür. `--stride` veya `--tiles-per-second` değerini yükseltin ya da süreyi sabit tutan `timelapse --duration` veya bir `preset` kullanın.

</details>

<details>
<summary><strong>Aynı karo tekrar tekrar çıkıyor</strong></summary>

Açık bir gökyüzü gibi düz alanlar tek renktir ve en yakın karo hep aynı olur. O renge yakın daha çok görsel içeren bir havuz çeşitliliği artırır.

</details>

<details>
<summary><strong>Renkler soluk veya yanlış görünüyor</strong></summary>

Havuzda eksik renklere yakın karo yok. Canlı renkli ya da çok koyu veya çok açık görseller ekleyin.

</details>

<details>
<summary><strong>Mozaikte ne olduğu zor anlaşılıyor</strong></summary>

Karolar görsele göre fazla büyük. `--stride` değerini düşürün veya daha büyük bir fotoğrafla başlayın. Kabaca, bir yüzün tanınması için uzun kenarda en az 80 karo gerekir.

</details>

<details>
<summary><strong>"Unknown file type" hatası</strong></summary>

Biçimi çıktı yolu belirler. Videolar için `.mp4`, `.mov`, `.m4v` veya `.mkv`, görseller için `.png` veya `.jpg` kullanın.

</details>

<details>
<summary><strong>Başlıklarda harfler eksik</strong></summary>

Başlık için, içindeki harfleri barındıran bir yazı tipi kurulu olmalıdır. Linux'ta `apt install fonts-dejavu-core`, Çince, Japonca ve Korece için `apt install fonts-noto-cjk` ile kurabilirsiniz. Docker imajında DejaVu Sans vardır.

</details>

Başka bir sorun mu var? Lütfen [bir issue açın](https://github.com/aliyilmazco/mosavid/issues/new/choose).

## Katkıda bulunma

Hata bildirimleri, fikirler ve pull request'ler memnuniyetle karşılanır. Kurulumu ve kontrolleri [CONTRIBUTING.md](../../CONTRIBUTING.md), her sürümde nelerin değiştiğini [CHANGELOG.md](../../CHANGELOG.md) anlatır.

## Görsel kaynakları

Tüm görsellerdeki eserler kamu malıdır.

- **Karolar:** [Art Institute of Chicago](https://www.artic.edu/open-access/open-access-images) koleksiyonundan [CC0](https://creativecommons.org/publicdomain/zero/1.0/) ile yayımlanmış 800 eser; başlıkları, sanatçıları ve bağlantıları [CREDITS.csv](../../mosavid/tiles/CREDITS.csv) dosyasında
- **Büyük Dalga**, Katsushika Hokusai: [The Metropolitan Museum of Art](https://www.metmuseum.org/art/collection/search/45434), CC0
- **Mona Lisa**, Leonardo da Vinci: [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Mona_Lisa,_by_Leonardo_da_Vinci,_from_C2RMF_retouched.jpg), kamu malı

## Lisans

[MIT](../../LICENSE)
