"""Sabit hız modeliyle Kalman filtresi.

Durum: [x, y, vx, vy]. Hız piksel/kare. Kamera yalnızca x ve y'yi ölçer,
filtre hızı konumun nasıl değiştiğinden kendisi çıkarır.
"""
import numpy as np

# Yeni konum = konum + hız, hız aynı kalır
F = np.array([[1, 0, 1, 0], [0, 1, 0, 1], [0, 0, 1, 0], [0, 0, 0, 1]], float)
# Durumun yalnızca konum kısmını görüyoruz
H = np.array([[1, 0, 0, 0], [0, 1, 0, 0]], float)


class Kalman:
    def __init__(self, konum, ivme=0.1, olcum_hatasi=1.0):
        self.durum = np.array([*konum, 0, 0], float)
        # Başta konumdan emin sayılırız, hızı hiç bilmiyoruz
        self.P = np.diag([olcum_hatasi**2, olcum_hatasi**2, 100, 100]).astype(float)
        # Q: nesne sabit hızdan ne kadar sapabilir
        g = np.array([[0.5, 0], [0, 0.5], [1, 0], [0, 1]])
        self.Q = g @ g.T * ivme**2
        # R: ölçülen konum ne kadar hatalı
        self.R = np.eye(2) * olcum_hatasi**2

    @property
    def konum(self):
        return self.durum[:2]

    @property
    def belirsizlik(self):
        """Konumun standart sapması (piksel), en kötü yönde."""
        return float(np.sqrt(np.linalg.eigvalsh(self.P[:2, :2])[-1]))

    def tahmin_et(self):
        """Bir kare ileri git. Belirsizlik artar."""
        self.durum = F @ self.durum
        self.P = F @ self.P @ F.T + self.Q

    def duzelt(self, olcum):
        """Tahmini ölçümle birleştir. Belirsizlik azalır."""
        S = H @ self.P @ H.T + self.R
        K = self.P @ H.T @ np.linalg.inv(S)  # ölçüme ne kadar güveneceğiz
        self.durum = self.durum + K @ (np.asarray(olcum) - self.konum)
        self.P = (np.eye(4) - K @ H) @ self.P
