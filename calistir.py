"""Yapay sahnede takibi dener, hatayı ölçer ve sonuc.png dosyasını oluşturur."""
import cv2
import numpy as np

import sahne
from algilama import hareket_maskesi, parcalari_bul
from takip import Takipci

PEMBE, GRI, BEYAZ = (165, 92, 255), (120, 120, 120), (255, 255, 255)


def dene(tohum=1):
    """Her kare için (gerçek konum, takip sonucu, son görülen yer, görünüyor mu)."""
    arka, takipci, son, satirlar = sahne.arka_plan(), Takipci(), None, []
    for kare, gercek in sahne.kareler(tohum):
        adaylar = parcalari_bul(hareket_maskesi(kare, arka))
        konum = takipci.guncelle(adaylar)
        if takipci.gorunuyor:
            son = konum
        satirlar.append((gercek, konum, son, takipci.gorunuyor))
    return satirlar


def hata(a, b):
    return float(np.hypot(a[0] - b[0], a[1] - b[1]))


def olc(tohumlar=range(20)):
    """Hataları görünen ve kayıp kareler için ayrı ayrı toplar."""
    gorunen, kayip, bekleyen = [], [], []
    for t in tohumlar:
        for gercek, konum, son, gorunuyor in dene(t):
            if gorunuyor:
                gorunen.append(hata(gercek, konum))
            else:
                kayip.append(hata(gercek, konum))
                bekleyen.append(hata(gercek, son))
    return gorunen, kayip, bekleyen


def ciz(satirlar, dosya):
    s = 2  # daha net çizim için iki kat büyüklük
    tuval = np.full((sahne.YUKSEKLIK * s, sahne.GENISLIK * s, 3), 24, np.uint8)
    cv2.rectangle(tuval, (sahne.DIREK[0] * s, 0), (sahne.DIREK[1] * s, sahne.YUKSEKLIK * s), (60, 54, 48), -1)
    yol = np.array([g for g, *_ in satirlar]) * s
    cv2.polylines(tuval, [yol.round().astype(int)], False, GRI, 2, cv2.LINE_AA)
    for _, konum, _, gorunuyor in satirlar:
        m = tuple(int(round(v * s)) for v in konum)
        cv2.circle(tuval, m, 6, PEMBE if gorunuyor else BEYAZ, -1 if gorunuyor else 2, cv2.LINE_AA)
    cv2.imwrite(dosya, tuval)


if __name__ == "__main__":
    ciz(dene(), "sonuc.png")
    gorunen, kayip, bekleyen = olc()
    print(f"20 deneme, görünen {len(gorunen)} kare, kayıp {len(kayip)} kare")
    print(f"Görünürken ortalama hata        : {np.mean(gorunen):.2f} piksel")
    print(f"Kayıpken, Kalman tahmini        : {np.mean(kayip):.2f} (en çok {max(kayip):.2f}) piksel")
    print(f"Kayıpken, son görülen yerde kal : {np.mean(bekleyen):.2f} (en çok {max(bekleyen):.2f}) piksel")
