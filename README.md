# Nesne Takibi

Kamera hareket eden bir nesneyi izliyor. Nesne bir direğin arkasına giriyor ve birkaç kare boyunca hiç görünmüyor. Bu sırada nerede olduğunu nasıl bilebiliriz?

Program nesneyi arka plandan ayırıyor, hızını Kalman filtresiyle hesaplıyor ve görünmediği karelerde yerini tahmin ediyor. Nesne direğin diğer tarafından çıkınca takip kaldığı yerden devam ediyor.

![Pembe noktalar nesnenin görüldüğü, beyaz halkalar tahmin edildiği kareleri gösteriyor](sonuc.png)

*Pembe noktalar nesnenin görüldüğü, beyaz halkalar yalnızca tahmin edildiği kareler. İnce gri çizgi gerçek yol.*

## Sonuç

Ölçüm, nesnenin gerçek yerinin bilindiği yapay bir sahnede yapılıyor. Farklı gürültülerle 20 deneme, toplam 2.400 kare var.

| Durum | Ortalama hata | En büyük hata |
| --- | ---: | ---: |
| Nesne görünürken | 0,41 piksel | |
| Direğin arkasında, Kalman tahmini | 6,94 piksel | 11,80 piksel |
| Direğin arkasında, son görülen yerde beklersek | 38,38 piksel | 69,61 piksel |

Tahmin tam isabetli değil, çünkü nesne direğin arkasındayken yön değiştiriyor. Filtre ise hızın aynı kaldığını varsayıyor.

## Çalıştırma

```sh
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python calistir.py
```

Kendi videonda veya bilgisayarın kamerasında denemek için:

```sh
python video.py video.mp4
python video.py 0
python video.py video.mp4 --kaydet cikti.mp4
```

Testler: `python -m pytest -q`

## Nasıl çalışıyor?

1. **Algılama** ([algilama.py](algilama.py)): Kare, boş arka plandan çıkarılıyor. Değişen piksellerden küçük parçalar eleniyor, kalanların merkezi bulunuyor.
2. **Tahmin** ([kalman.py](kalman.py)): Filtre konumu ve hızı tutuyor. Her karede nesneyi hızı kadar ilerletiyor, sonra ölçümle düzeltiyor. Ölçüm yoksa yalnızca ilerletiyor ve belirsizliği artırıyor.
3. **Eşleştirme** ([takip.py](takip.py)): Birden fazla parça varsa tahmine en yakın olan seçiliyor. Çok uzaktaki parçalar kabul edilmiyor. Nesne 30 kareden uzun süre görünmezse takip bitiyor.

Kalman filtresi hazır kütüphaneden alınmadı, NumPy ile yazıldı. Gerçek videoda boş arka plan görüntüsü olmadığı için `video.py` arka planı OpenCV'nin MOG2 yöntemiyle öğreniyor.

## Sınırlar

- Tek nesne izleniyor ve kameranın sabit durması gerekiyor.
- Nesnenin ne olduğu tanınmıyor, yalnızca hareketine bakılıyor. OpenCV'nin [yaya videosunda](https://github.com/opencv/opencv/blob/4.x/samples/data/vtest.avi) yapılan denemede yakın geçen kişiler birbirine karıştığında takip başka birine atlayabildi.
- Tablodaki sayılar yapay sahneye ait. Gerçek videoda doğru konumlar bilinmediği için hata ölçülmedi.
