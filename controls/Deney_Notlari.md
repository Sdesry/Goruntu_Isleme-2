# Aşama 8 | Kontroller ve bonus incelemeleri

A, E18'i ve B, U-Net'i gösterir. Aşağıdaki yüzdeler aksi belirtilmedikçe testte dengeli doğruluktur. İki kaydın zaman blokları karşılaştırılmıştır. Aynı izler farklı karelerde tekrar edebilir.

## Zorunlu incelemeler

**Görsel tahmin.** Sayısal sonuçlardan önce kaydedilen 10 kişisel tahmin ile A-D12 ve B-D12 aynı 10 doğrulama karesinde doğru çıktı. Her sekanstan beş örnek vardır. Ortak yanlış yoktur. Örneklem, insan ve algoritma arasında genel bir üstünlük veya eşdeğerlik göstermek için yetersizdir.

**Ön işleme.** Aynı nesnelerde ham, kare bazlı min–maks ve CLAHE sırasıyla A için %69,02, %53,71 ve %53,77, B için %66,51, %60,24 ve %59,44 verdi. CLAHE, min–maks sonrası yuvarlanmış uint8 görüntüde clipLimit 2,0 ve 8 × 8 ızgarayla uygulandı. Her dönüşüm için ölçek ve merkezler geliştirmede yeniden hesaplandı. Mutlak parlaklığın değişmesi sekans ayrımını zayıflatmış olabilir.

**Sınır etkisi.** 42 aktif GT karesindeki 207 anotasyonun 90'ı her iki yöntemle en az 0,50 IoU üzerinden bire bir eşleşti. Geliştirme, doğrulama ve testte sırasıyla 46, 33 ve 11 ortak nesne vardı. Eşleşmeyen GT sayıları A için 117, B için 41'dir. Eşleşmeyen 1.381 A ve 961 B tahmini, kısmi anotasyon nedeniyle doğrudan yanlış pozitif sayılamaz. Altı ölçünün ortalama mutlak hatası da B'de daha düşüktür. Örneğin alan hatası 481,63'ten 96,16 pikselkareye, çevre hatası 123,28'den 6,59 piksele iner. Bu sonuç yalnızca ortak nesneler içindir. Ayrı grup sonuçları boundary_by_split.csv dosyasındadır.

## Hata galerisi

ST, bilgisayar destekli referanstır. Aşağıdaki örnekler, model ile ST arasındaki farkları gösterir. Nedenler görsel incelemeye dayanan olasılıklardır.

- **Birleşme, B, 01/011.** İki çekirdek arasındaki dar temas, tek bağlı bileşen oluşmasına yol açmış olabilir.
- **Parçalanma, A, 01/010.** Çekirdek içindeki karanlık alanlar Otsu eşiğinin altında kaldığında parlak bölgeler ayrılabilir.
- **Fazladan tespit, B, 02/011.** ST'de karşılığı olmayan zayıf sinyal çekirdek olarak işaretlendi. ST eksikliği de olasıdır.
- **Kaçırma, A, 02/016.** Düşük kontrast ve küçük bileşenlerin elenmesi ST nesnesinin kaybına katkıda bulunabilir.
- **Yanlış sınıf, B-D07, 02/012.** 9 numaralı nesne ST ile iyi örtüşmesine rağmen 01 merkezine daha yakındı. Uzaklıklar 2,246 ve 4,767 idi. Parlak ve heterojen görünüm 01 örnekleriyle benzerlik oluşturmuş olabilir.

## Bonuslar

**B1.** GT maskeleriyle 99 geliştirme ve 41 test nesnesinde D07 uygulandı. Dengeli doğruluk %85,65 ve F1 0,8571 çıktı. Testte 02 etiketlerinin tamamı tek kareden gelir. Kapsamı doğrulamak için 0,50 IoU eşleşmesi kullanıldığında 01 geliştirme sekansında A ve B için uygun nesne kalmadı. Bu yüzden üç yöntem aynı kapsamda karşılaştırılamadı. GT sonucu tek başına keşifseldir. ST ikame edilmedi.

**B2.** D07'nin sabit test tahminlerinden ortak 11 nesne seçildi. Tamamı 02/001 karesindedir. Üçünü iki yöntem, ikisini yalnız A doğru bildi. Yalnız B'nin doğru bildiği örnek yoktu. Altısında ikisi de yanıldı. Tüm nesnelerde A ve B'nin dengeli doğruluğu %69,02 ve %66,51 iken bu tek sınıflı alt kümede dengeli doğruluk tanımsızdır. Karşılaştırmalı F1 de NA olarak bırakıldı.

**B3.** Aynı 34 test karesinde tüm kare ortalaması %100, arka planın sekiz özelliği %82,35, A ve B çekirdek ortalamalarının kare ortalaması %100 verdi. A-D13 %100 ve B-D13 %97,06 idi. Arka plan, iki maskenin birleşiminin 3 piksel yarıçaplı diskle genişletilmiş halinin tersidir. Aydınlatma, kayıt ayarları veya maskelerin dışındaki zayıf hücre sinyali sekans bilgisini taşıyabilir. Kare ortalaması tek başına iki kaydı ayırdığı için yüksek başarı biyolojik bir ayrım kanıtı değildir.

**B4.** Testteki 01 izlerinin 22/23'ü, 02 izlerinin 21/32'si geliştirmede de görüldü. 791 TRA işareti için A'da 505, B'de 769 eşleşme bulundu. Eşleşmeyen işaretler 286 ve 22, eşleşmeyen tahminler 651 ve 155'tir. Tekrarlayan izler çıkarılınca A'da tek sınıftan 13 gözlem kaldı. B'de dengeli doğruluk %64,34'ten %73,53'e çıktı, ancak 769 yerine 71 gözlem değerlendirildi. Örnek bileşimi değiştiğinden bu fark nedensel bir etki olarak yorumlanamaz.
