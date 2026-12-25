import cv2
import numpy as np

import sahne
from algilama import parcalari_bul
from calistir import dene, olc
from kalman import Kalman
from takip import Takipci


def maske(*daireler):
    m = np.zeros((100, 200), np.uint8)
    for x, y, r in daireler:
        cv2.circle(m, (x, y), r, 255, -1)
    return m


def test_kucuk_parcalar_elenir():
    assert parcalari_bul(maske()) == []
    assert parcalari_bul(maske((50, 50, 3))) == []


def test_parcalar_buyukten_kucuge_siralanir():
    ilk, ikinci = parcalari_bul(maske((40, 30, 8), (150, 60, 14)))
    assert np.allclose(ilk, (150, 60), atol=1)
    assert np.allclose(ikinci, (40, 30), atol=1)


def test_kalman_hizi_ogrenir():
    f = Kalman((0, 0))
    for i in range(1, 30):
        f.tahmin_et()
        f.duzelt((3 * i, -2 * i))
    assert np.allclose(f.durum[2:], (3, -2), atol=0.05)


def test_belirsizlik_gorunmeyince_artar_gorununce_azalir():
    f = Kalman((0, 0))
    for _ in range(20):
        f.tahmin_et()
        f.duzelt((0, 0))
    once = f.belirsizlik
    for _ in range(10):
        f.tahmin_et()
    kayipken = f.belirsizlik
    f.duzelt((0, 0))
    assert once < kayipken and f.belirsizlik < kayipken


def test_uzaktaki_buyuk_parcaya_atlamaz():
    t = Takipci()
    for i in range(20):
        t.guncelle([(50 + 2 * i, 50)])
    # Listenin başında (en büyük) uzak bir parça var, asıl nesne ikinci sırada
    konum = t.guncelle([(400, 300), (90, 50)])
    assert np.allclose(konum, (90, 50), atol=2)


def test_uzun_sure_gorunmezse_takip_biter():
    t = Takipci(en_fazla_kayip=5)
    t.guncelle([(10, 10)])
    assert all(t.guncelle([]) is not None for _ in range(5))
    assert t.guncelle([]) is None


def test_direkten_sonra_ayni_nesne_izlenir():
    satirlar = dene()
    assert any(not gorunuyor for *_, gorunuyor in satirlar)
    gercek, konum, _, gorunuyor = satirlar[-1]
    assert gorunuyor and np.hypot(konum[0] - gercek[0], konum[1] - gercek[1]) < 3


def test_kayipken_tahmin_beklemekten_iyi():
    _, kayip, bekleyen = olc(range(3))
    assert np.mean(kayip) < np.mean(bekleyen) / 3
