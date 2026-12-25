"""Deneme sahnesi: nesnenin gerçek yerini bildiğimiz yapay bir video.

Gerçek videoda nesnenin tam yerini bilemeyiz, bu yüzden hatayı da ölçemeyiz.
Burada her karenin doğru cevabı elimizde.
"""
import cv2
import numpy as np

GENISLIK, YUKSEKLIK = 640, 360
KARE_SAYISI = 120
YARICAP = 12
DIREK = (300, 370)  # nesne bu iki x değeri arasında direğin arkasında kalır


def arka_plan():
    """Nesnesiz, sabit görüntü."""
    satirlar = np.linspace(170, 110, YUKSEKLIK, dtype=np.uint8)
    return np.repeat(satirlar[:, None], GENISLIK, axis=1)


def gercek_konum(i):
    """i numaralı karede nesnenin merkezi (x, y)."""
    x = 30 + 4.8 * i
    y = 180 - 70 * np.sin(i / 38)
    return x, y


def kareler(tohum=1):
    """Sırayla (gri görüntü, gerçek konum) üretir."""
    rastgele = np.random.default_rng(tohum)
    for i in range(KARE_SAYISI):
        kare = arka_plan()
        x, y = gercek_konum(i)
        cv2.circle(kare, (round(x), round(y)), YARICAP, 40, -1)
        # Dikkat dağıtan küçük hareketler (yaprak, kuş gibi)
        for _ in range(3):
            px, py = int(rastgele.integers(10, 630)), int(rastgele.integers(10, 350))
            cv2.circle(kare, (px, py), 4, 40, -1)
        kare[:, DIREK[0]:DIREK[1]] = arka_plan()[:, DIREK[0]:DIREK[1]]
        gurultu = rastgele.normal(0, 5, kare.shape)
        yield np.clip(kare + gurultu, 0, 255).astype(np.uint8), (x, y)
