"""Karede hareket eden nesneyi bulur."""
import cv2
import numpy as np

ESIK = 30
EN_KUCUK_ALAN = 150  # bundan küçük parçaları nesne saymıyoruz


def hareket_maskesi(kare, arka_plan):
    """Arka plandan farklı pikselleri 255, diğerlerini 0 yapar."""
    fark = cv2.absdiff(kare, arka_plan)
    _, maske = cv2.threshold(fark, ESIK, 255, cv2.THRESH_BINARY)
    # Açma işlemi: gürültüden kalan tek tük pikselleri siler
    return cv2.morphologyEx(maske, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))


def parcalari_bul(maske):
    """Yeterince büyük parçaların merkezlerini büyükten küçüğe sıralar."""
    _, _, istatistikler, merkezler = cv2.connectedComponentsWithStats(maske)
    alanlar = istatistikler[:, cv2.CC_STAT_AREA]
    # 0 numaralı parça arka plandır
    adaylar = [i for i in range(1, len(alanlar)) if alanlar[i] >= EN_KUCUK_ALAN]
    adaylar.sort(key=lambda i: alanlar[i], reverse=True)
    return [tuple(merkezler[i]) for i in adaylar]
