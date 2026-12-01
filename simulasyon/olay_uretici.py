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
from datetime import datetime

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
    """Bir gün boyunca olayları ZAMAN SIRASIYLA yield eder.

    TODO (Ege):
    1. rng = random.Random(seed) kullan, böylece aynı seed aynı günü üretir
    2. Her saat için SAATLIK_YOGUNLUK'a göre araç sayısı belirle
       (örn. rng.randint(0, 2 * ortalama))
    3. Her araç için: rastgele dakikada GIRIS olayı, rastgele süre
       (15 dk - 5 saat) sonra CIKIS olayı. Abone olup olmadığı ABONE_ORANI ile.
    4. Olayları zamana göre sıralı yield et (ipucu: heapq)
    5. Çıkışı gece yarısını geçen araçlar 23:59'da çıksın
    6. Aynı gün aynı plaka iki kez üretilmesin (kullanılanları bir set'te tut)
    """
    raise NotImplementedError
