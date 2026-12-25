"""Gerçek videoda veya kamerada takip.

    python video.py video.mp4
    python video.py 0                       (bilgisayarın kamerası)
    python video.py video.mp4 --kaydet cikti.mp4
"""
import argparse

import cv2
import numpy as np

from algilama import parcalari_bul
from takip import Takipci

PEMBE, BEYAZ = (165, 92, 255), (255, 255, 255)


def main():
    p = argparse.ArgumentParser(description="Videoda hareketli nesne takibi")
    p.add_argument("kaynak", help="video dosyası veya kamera numarası")
    p.add_argument("--kaydet", help="sonucu bu dosyaya yaz, pencere açma")
    p.add_argument("--isinma", type=int, default=30, help="arka planı öğrenmek için geçen kare sayısı")
    a = p.parse_args()

    video = cv2.VideoCapture(int(a.kaynak) if a.kaynak.isdigit() else a.kaynak)
    if not video.isOpened():
        p.error(f"açılamadı: {a.kaynak}")
    # Gerçek videoda boş arka plan elimizde yok, OpenCV'nin MOG2 yöntemi öğreniyor
    ogrenen = cv2.createBackgroundSubtractorMOG2(history=300, varThreshold=32, detectShadows=True)
    takipci = Takipci(ivme=0.5, olcum_hatasi=4)
    yazici, iz, i, gorulen, tahmin = None, [], 0, 0, 0

    while True:
        tamam, kare = video.read()
        if not tamam:
            break
        maske = ogrenen.apply(kare)
        maske = cv2.threshold(maske, 200, 255, cv2.THRESH_BINARY)[1]  # gölgeler 127, onları at
        maske = cv2.morphologyEx(maske, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        maske = cv2.morphologyEx(maske, cv2.MORPH_CLOSE, np.ones((15, 9), np.uint8))
        i += 1
        konum = takipci.guncelle(parcalari_bul(maske)) if i > a.isinma else None
        if konum is None:
            iz.clear()
        else:
            m = tuple(int(round(v)) for v in konum)
            iz.append(m)
            gorulen += takipci.gorunuyor
            tahmin += not takipci.gorunuyor
            cv2.polylines(kare, [np.array(iz[-60:])], False, PEMBE, 2, cv2.LINE_AA)
            cv2.circle(kare, m, 14, PEMBE if takipci.gorunuyor else BEYAZ, 2, cv2.LINE_AA)
        if a.kaydet:
            if yazici is None:
                boyut = (kare.shape[1], kare.shape[0])
                yazici = cv2.VideoWriter(a.kaydet, cv2.VideoWriter_fourcc(*"mp4v"), video.get(cv2.CAP_PROP_FPS) or 30, boyut)
            yazici.write(kare)
        else:
            cv2.imshow("Nesne takibi (cikmak icin q)", kare)
            if cv2.waitKey(15) & 0xFF == ord("q"):
                break
    video.release()
    if yazici:
        yazici.release()
    print(f"{i} kare okundu, {gorulen} karede görüldü, {tahmin} karede tahmin edildi")


if __name__ == "__main__":
    main()
