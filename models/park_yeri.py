"""Tek bir park yeri. Sorumlu: Burhan

Park yerindeki sensörü temsil eder: plaka varsa dolu, yoksa boş.
"""
from __future__ import annotations


class ParkYeri:
    def __init__(self, kod: str, kat_no: int) -> None:
        self.kod = kod  # örn. "K1-05"
        self.kat_no = kat_no
        self.plaka: str | None = None

    @property
    def bos(self) -> bool:
        """Sensör okuması: yer boş mu?"""
        return self.plaka is None

    def park_et(self, plaka: str) -> None:
        """Aracı bu yere park eder.

        TODO (Burhan):
        - Yer doluysa ValueError fırlat
        - Değilse self.plaka = plaka
        """
        raise NotImplementedError

    def bosalt(self) -> str:
        """Yeri boşaltır ve çıkan aracın plakasını döndürür.

        TODO (Burhan):
        - Yer zaten boşsa ValueError fırlat
        - Plakayı döndür, self.plaka = None yap
        """
        raise NotImplementedError

    def __repr__(self) -> str:
        durum = "BOŞ" if self.bos else self.plaka
        return f"ParkYeri({self.kod}, {durum})"
