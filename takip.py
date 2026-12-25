"""Bulunan parçalardan tek bir nesneyi kareler boyunca izler."""
import numpy as np

from kalman import Kalman


class Takipci:
    def __init__(self, kapi=25, en_fazla_kayip=30, ivme=0.1, olcum_hatasi=1.0):
        self.kapi = kapi                      # tahmine bu kadar yakın parçalar kabul edilir
        self.en_fazla_kayip = en_fazla_kayip  # bu kadar kare görünmezse takip biter
        self.ayar = {"ivme": ivme, "olcum_hatasi": olcum_hatasi}
        self.filtre = None
        self.kayip = 0

    @property
    def gorunuyor(self):
        return self.filtre is not None and self.kayip == 0

    def guncelle(self, adaylar):
        """Yeni karedeki parçaları alır, nesnenin konumunu veya None döndürür."""
        if self.filtre is None:
            if not adaylar:
                return None
            self.filtre = Kalman(adaylar[0], **self.ayar)  # en büyük parça
            self.kayip = 0
            return self.filtre.konum.copy()

        self.filtre.tahmin_et()
        uzaklik = lambda a: np.hypot(*(np.asarray(a) - self.filtre.konum))
        en_yakin = min(adaylar, key=uzaklik, default=None)
        # Nesne uzun süre görünmediyse tahmin de belirsizleşir, kapı genişler
        if en_yakin is not None and uzaklik(en_yakin) <= self.kapi + 2 * self.filtre.belirsizlik:
            self.filtre.duzelt(en_yakin)
            self.kayip = 0
        else:
            self.kayip += 1
            if self.kayip > self.en_fazla_kayip:
                self.filtre = None
                return None
        return self.filtre.konum.copy()
