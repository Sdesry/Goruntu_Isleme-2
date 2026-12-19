# Sayısal Görüntü İşleme | Fluo-N2DH-GOWT1

Bu çalışmada E18 (A) ve U-Net (B) maskelerinden elde edilen özelliklerle 01 ve 02 sekansları ayırt edilir. Etiketler sırasıyla 0 ve 1'dir. Deneyler iki kayıtla sınırlıdır.

## Tahminlerin kaydı

- `stage7a.py` Aşama 1, 5 ve 6 sonuç arşivlerini sırayla okuyarak tahminleri üretir. Python 3.12, NumPy ve pandas kullanır.
- `split.csv` ortak zaman bloklarını, `config.json` özellikleri, karar kurallarını ve merkezleri içerir. Başlangıç değeri 31040'tır.
- `predictions.csv` doğrulama ve test tahminlerini içerir. Sekans, kare numarası, etiket ve nesne kimliği sınıflandırıcıya girdi olarak verilmez. Karar verilemeyen kareler için −1 ayrılmıştır.
- `validation_metrics.csv` ve `D12_candidates.csv` yalnızca doğrulama verisinden hesaplanır. D12, eşit dengeli doğrulukta daha küçük boyutu seçer.
- `SHA256SUMS` dosyası tahmin kaydının bütünlüğünü denetlemeyi sağlar.

## Yeniden üretim

Üç aşamanın çıktı arşivleri aynı dizindeyken aşağıdaki komut ayrı bir klasöre sonuç yazar.

```bash
python stage7a.py Asama_1_Sonuclar_31040.zip Asama_5_Sonuclar_31040.zip Asama_6_Sonuclar_31040.zip tekrar
```

[Cell Tracking Challenge eğitim verisi](https://celltrackingchallenge.net/2d-datasets/) kullanılmıştır. Ham görüntüler, maskeler ve eğitim ağırlıkları özel teslimde tutulur.
