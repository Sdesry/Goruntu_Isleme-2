# Hücre çekirdeklerinden görüntü sekansının belirlenmesi

Sayısal Görüntü İşleme · 2026–2027 güz dönemi · Fluo-N2DH-GOWT1

Klasik E18 (A) ve sıfırdan eğitilmiş 2B U-Net (B) aynı 164 karede çalışır. Amaç, tek çekirdeğin veya tüm karenin 01 ve 02 kayıtlarından hangisine ait olduğunu belirlemektir. Sekans 01 sınıf 0, 02 sınıf 1'dir. Aynı izler farklı zamanlarda tekrarlanabildiği için bulgular bu iki kayıtla sınırlıdır.

## Dosyalar

| Dosya | İşlev |
|---|---|
| [main.ipynb](main.ipynb) | Envanter, görsel kontrol, E18, U-Net çıktı kontrolü, son işlem, ölçüm, seçim, 32 deney, test ve bonuslar |
| [UNet_Starter.ipynb](UNet_Starter.ipynb) | Öğretim elemanının UNet_Starter_v2.ipynb dosyasından uyarlanmış nihai eğitim |
| [split.csv](split.csv), [config.json](config.json) | Zaman blokları, ayarlar, merkezler ve öznitelik listeleri |
| [training.csv](training.csv), [validation.csv](validation.csv), [inference.csv](inference.csv) | Epoch kaydı, doğrulama ST ölçümleri ve tahmin süreleri |
| [segmentation.csv](segmentation.csv), [segmentation_summary.csv](segmentation_summary.csv) | ST piksel ölçümleri, TRA sayımı ve süreler |
| [cells.csv](cells.csv), [frames.csv](frames.csv), [selection.csv](selection.csv) | Çekirdek ve kare tabloları ile istatistiksel seçim |
| [Oznitelik_Sozlugu.csv](Oznitelik_Sozlugu.csv), [glcm_summary.csv](glcm_summary.csv) | Ölçü tanımları ve doku deneyi |
| [predictions.csv](predictions.csv), [metrics.csv](metrics.csv) | Sabit kararlar ve 32 deneyin doğrulama/test sonuçları |
| [TEST.md](TEST.md), [kontrol notları](controls/Deney_Notlari.md) | Değerlendirme yöntemi, hata analizi ve bonusların kapsamı |

## Veriye erişim

[Cell Tracking Challenge](https://celltrackingchallenge.net/2d-datasets/) sayfasındaki [Fluo-N2DH-GOWT1 eğitim ZIP dosyasını](https://data.celltrackingchallenge.net/training-datasets/Fluo-N2DH-GOWT1.zip) kullanın. Ayrı yarışma testi kullanılmaz. Arşivdeki 01, 02, 01_GT, 02_GT, 01_ST ve 02_ST klasörleri aynı kök altında olmalıdır. Kaynak yoksa defter resmî eğitim ZIP dosyasını geçici alana indirmeyi dener.

## Kayıtlı deneyi tekrarlama

1. Özel teknik paketi açın. `main.ipynb`, `Asama_1_Sonuclar_31040.zip` ve `UNet_final_31040.zip` aynı dizinde olmalıdır. İki ZIP dosyasını açmadan bırakın. İlki özgün görsel yanıtları, ikincisi nihai model ağırlıklarını ve maskeleri taşır.
2. Yerel çalışmada bu dizinde Python 3.12 ile aşağıdaki komutları çalıştırın. Colab'da mevcut paketlerle başlayabilir, dosyaları Drive'da `Goruntu_Isleme_Projesi_2` klasörüne koyabilirsiniz. Defter özgün Asama_1 ve Asama_3/final alt dizinlerini de tanır.
3. Temiz çekirdekte `main.ipynb` hücrelerini sırayla çalıştırın. CPU yeterlidir. Sonuçlar her çalışmada yeni bir `Tekrar_*` klasörüne yazılır. Görsel yanıt arşivi yoksa ilk aşamada kullanıcıdan on tahmin istenir.
4. Yeni çıktıları `Asama_7A/predictions.csv` ve `Asama_7B/metrics.csv` üzerinden karşılaştırın. Dosya adları, konum ve kimlik alanları model girdilerine katılmaz.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyterlab
```

Windows PowerShell için etkinleştirme komutu `.venv\Scripts\Activate.ps1` şeklindedir. Özel konumlar için ilk hücreden önce SGI_PROJECT değişkenini proje dizinine, SGI_DATA değişkenini açılmış Fluo-N2DH-GOWT1 köküne ayarlayın. Linux'ta SGI_WORKERS isteğe bağlıdır. Varsayılan tek süreçtir.

## Sıfırdan eğitim

Yeni bir eğitim için önce `UNet_Starter.ipynb` dosyasını temiz bir GPU oturumunda çalıştırın. Bu yol özel model ZIP dosyası olmayan kullanıcılar için de uygundur. Colab'da mevcut CUDA uyumlu PyTorch kurulumunu koruyun. Yerel eğitim için `python -m pip install -r requirements-training.txt` komutu kullanılabilir. Dersin nihai koşusu Tesla T4 ve PyTorch 2.14.1+cu130 ile yapıldı. E18'in ilk Colab koşusunda NumPy 2.4.6, temiz analiz tekrarında 2.3.5 kullanıldı.

- Seed 31040. PILOT=False. Tek kanallı 256 × 256 yamalar, batch 8, Adam 0,001, BCEWithLogits + Dice kaybı.
- Geliştirme 043–091, doğrulama 022–037 ve test 000–016. Tamponlar 017–021 ve 038–042.
- En yüksek ortalama doğrulama ST Dice değerine sahip model seçilir. Beş epoch iyileşme olmazsa eğitim durur. Nihai koşu 16 epoch sürdü ve 11. epoch seçildi.
- Yeni ZIP, `Yeni_Egitim_*` klasöründedir. Bu ZIP ile devam etmek için ayrı bir proje dizinine kopyalayın veya ana defterin ilk hücresindeki FINAL yolunu değiştirin. Yeni eğitimde sayısal sonuçlar ve süreler donanıma göre değişebilir.

## Deney kayıtları

1. [Kararlar ve yapılandırma](https://github.com/Sdesry/Goruntu_Isleme-2/commit/dbd3cc9c9ec5f6750331304c679ffb681db1e643) test ölçümü öncesinde kaydedildi.
2. [Test sonuçları](https://github.com/Sdesry/Goruntu_Isleme-2/commit/0f28a4e46c0edc774863288c0e9b7a2d4bf6e6c4) sonraki commit'te eklendi.

`sha256sum -c SHA256SUMS` komutu ilk kayıttaki altı dosyayı denetler. Tekrar çalıştırma depoya yazmaz. Orijinal stage7a.py, Aşama 1, 5 ve 6 ZIP dosyalarıyla bağımsız olarak da çalıştırılabilir. stage7b.py çağrısı TEST.md içinde açıklanır.

## Sınırlılıklar ve paylaşım

Kısmi GT maskeleri için yalnız eşleşmiş nesneler değerlendirilir. D13'te U-Net için 72 sütundan biri geliştirme grubunda sabit olduğu için 71 sütun kullanılır. B1 üçlü karşılaştırması için iki sınıfta yeterli ortak GT kapsamı yoktur. B2 ortak kümesi tek sınıflıdır. Kare parlaklığı iki kaydı tek başına ayırabildiğinden yüksek doğruluk biyolojik tanı başarısı olarak yorumlanamaz.

Ham görüntüler, maskeler, özel ağırlıklar ve görüntü içeren defter çıktıları depoya eklenmez. Defterleri yeniden paylaşmadan önce çıktıları temizleyin.
