# Test değerlendirmesi

Tahmin kaydı [dbd3cc9](https://github.com/Sdesry/Goruntu_Isleme-2/commit/dbd3cc9c9ec5f6750331304c679ffb681db1e643). Test değerlendirmesinde karar kuralları, merkezler ve tahminler değiştirilmedi.

- metrics.csv dosyasında 32 deney için doğrulama ve test ayrı tutulur. true0_pred1 gibi sütunlarda ilk sınıf gerçek, ikincisi tahmin edilendir. Pozitif sınıf 02'dir.
- validation_vs_test.csv dosyasındaki delta_pp, test ve doğrulama dengeli doğruluklarının yüzde puan farkıdır.
- segmentation.csv dosyasında tam kare piksel ölçümleri ST'ye, sayımlar TRA'ya dayanır. Süreler farklı donanımlarda ölçülmüştür. U-Net süresi T4 üzerinde ön işleme ve tahmin ile ayrı CPU son işleminin toplamıdır.
- gt_test_coverage.csv ve gt_test_pairs.csv uzman etiketlerini ayrı tutar. En yüksek IoU'dan başlayarak IoU ≥ 0,50 ile bire bir eşleştirme yapılır. Anotasyon kapsamı doğrulanmadığından eşleşmeyen tahminler yanlış pozitif sayılmaz.

## Yorum

D15 test dengeli doğruluğu A için 0,5451 ve B için 0,6150 oldu. D16'da A tüm karelere 02 dedi. B 34 kareyi de doğru etiketledi. 02 sekansının 008 numaralı karesinde B için oylar 14–14 oldu. Ortalama uzaklıklar 4,2063 ve 4,0353 olduğundan karar 02 oldu. Bu sonuçlar yalnızca iki kaydın ayrımı için geçerlidir.

## Yeniden çalıştırma

Depo kökünde stage7b.run işlevine sırayla depo dizini, dört arşivin yolları, Fluo-N2DH-GOWT1 dizini ve ayrı bir çıktı klasörü verilir. Özel arşivlerin sırası Asama_2_Sonuclar_31040.zip, A_E18_masks_31040.zip, Asama_4_Sonuclar_31040.zip ve B_masks_31040.zip şeklindedir. NumPy, pandas, OpenCV, Pillow ve Matplotlib kullanılır.
