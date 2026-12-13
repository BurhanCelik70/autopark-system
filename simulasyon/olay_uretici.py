"""Gün boyu araç giriş-çıkış olayları. Sorumlu: Ege

DERS KONUSU: Generator
    for olay in gunluk_olaylar(bugun, seed=42):
        ...
Olaylar listeye doldurulup döndürülmez, tek tek yield edilir.
"""
from __future__ import annotations

import random
from collections.abc import Generator
from dataclasses import dataclass
from datetime import datetime, timedelta
import heapq

GIRIS = "giris"
CIKIS = "cikis"

# Her saatte ortalama kaç araç giriş yapar (0-23). Sabah ve akşam yoğun.
SAATLIK_YOGUNLUK: dict[int, int] = {
    0: 1, 1: 0, 2: 0, 3: 0, 4: 0, 5: 1,
    6: 3, 7: 8, 8: 14, 9: 10, 10: 6, 11: 6,
    12: 9, 13: 8, 14: 5, 15: 5, 16: 7, 17: 12,
    18: 13, 19: 9, 20: 5, 21: 3, 22: 2, 23: 1,
}

ABONE_ORANI = 0.2  # araçların ~%20'si abone


@dataclass(frozen=True)
class AracOlayi:
    zaman: datetime
    tip: str  # GIRIS veya CIKIS
    plaka: str
    abone: bool = False


def rastgele_plaka(rng: random.Random) -> str:
    harfler = "ABCDEFGHJKLMNPRSTUVYZ"
    return f"34 {''.join(rng.choices(harfler, k=3))} {rng.randint(100, 999)}"


def gunluk_olaylar(
    tarih: datetime, seed: int | None = None
) -> Generator[AracOlayi, None, None]:
    """Bir gün boyunca olayları ZAMAN SIRASIYLA yield eder."""

   
    rng = random.Random(seed)

    olaylar = []
    kullanilan_plakalar = set()
    sira = 0

    gun_sonu = tarih.replace(
        hour=23, minute=59, second=0, microsecond=0
    )

    for saat in range(24):

        ortalama = SAATLIK_YOGUNLUK[saat]
        arac_sayisi = rng.randint(0, 2 * ortalama)

        for _ in range(arac_sayisi):

            # Daha önce kullanılmamış plaka üret
            plaka = rastgele_plaka(rng)

            while plaka in kullanilan_plakalar:
                plaka = rastgele_plaka(rng)

            kullanilan_plakalar.add(plaka)

            # Giriş zamanı
            dakika = rng.randint(0, 59)

            giris_zamani = tarih.replace(
                hour=saat,
                minute=dakika,
                second=0,
                microsecond=0
            )

            abone = rng.random() < ABONE_ORANI

            giris = AracOlayi(
                zaman=giris_zamani,
                tip=GIRIS,
                plaka=plaka,
                abone=abone
            )

            heapq.heappush(
                olaylar, (giris_zamani, sira, giris)
            )
            sira += 1

            # 15 dakika - 5 saat arasında kalış
            kalis_suresi = rng.randint(15, 300)

            cikis_zamani = giris_zamani + timedelta(
                minutes=kalis_suresi
            )

            if cikis_zamani > gun_sonu:
                cikis_zamani = gun_sonu

            cikis = AracOlayi(
                zaman=cikis_zamani,
                tip=CIKIS,
                plaka=plaka,
                abone=abone
            )

            heapq.heappush(
                olaylar, (cikis_zamani, sira, cikis)
            )
            sira += 1

    # Olayları zaman sırasıyla tek tek üret
    while olaylar:
        _, _, olay = heapq.heappop(olaylar)
        yield olay

