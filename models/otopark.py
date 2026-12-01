"""Otopark yönetimi. Sorumlu: Burhan

DERS KONUSU: Iterator
    for yer in otopark:  -> sadece BOŞ yerleri gezer

Bonus puan fikri: __iter__ içinde generator kullanmak yerine __next__ metodu
olan ayrı bir BosYerIterator sınıfı yazıp iterator protokolünü elle göstermek.
"""
from __future__ import annotations

from collections.abc import Iterator

from .kat import Kat
from .park_yeri import ParkYeri


class Otopark:
    def __init__(self, ad: str, kat_sayisi: int, kat_basi_yer: int) -> None:
        self.ad = ad
        self.katlar = [Kat(no, kat_basi_yer) for no in range(1, kat_sayisi + 1)]

    def __iter__(self) -> Iterator[ParkYeri]:
        """Tüm katlardaki BOŞ yerleri sırayla gezer.

        TODO (Burhan)
        """
        raise NotImplementedError

    @property
    def kapasite(self) -> int:
        return sum(len(kat) for kat in self.katlar)

    @property
    def bos_yer_sayisi(self) -> int:
        """TODO (Burhan)"""
        raise NotImplementedError

    def dolu_mu(self) -> bool:
        """Hiç boş yer kalmadıysa True. TODO (Burhan)"""
        raise NotImplementedError

    def arac_park_et(self, plaka: str) -> ParkYeri | None:
        """Aracı ilk boş yere park eder ve o yeri döndürür.

        TODO (Burhan): boş yer yoksa None döndür.
        """
        raise NotImplementedError

    def arac_cikar(self, plaka: str) -> ParkYeri:
        """Aracı bulup yerini boşaltır, boşalan yeri döndürür.

        TODO (Burhan): araç otoparkta yoksa KeyError fırlat.
        """
        raise NotImplementedError

    def bul(self, plaka: str) -> ParkYeri | None:
        """Plakanın park ettiği yeri bulur, yoksa None. TODO (Burhan)"""
        raise NotImplementedError

    def durum_ozeti(self) -> dict[int, float]:
        """{kat_no: doluluk_orani} sözlüğü. Arayüz ve rapor bunu kullanır."""
        return {kat.no: kat.doluluk_orani for kat in self.katlar}
