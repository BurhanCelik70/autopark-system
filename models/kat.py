"""Otoparkın bir katı. Sorumlu: Burhan"""
from __future__ import annotations

from collections.abc import Iterator

from .park_yeri import ParkYeri


class Kat:
    def __init__(self, no: int, yer_sayisi: int) -> None:
        self.no = no
        self._yerler = [ParkYeri(f"K{no}-{i:02d}", no) for i in range(1, yer_sayisi + 1)]

    def __iter__(self) -> Iterator[ParkYeri]:
        """Kattaki TÜM yerleri gezer."""
        return iter(self._yerler)

    def __len__(self) -> int:
        return len(self._yerler)

    def bos_yerler(self) -> Iterator[ParkYeri]:
        """Sadece BOŞ yerleri döndürür.

        TODO (Burhan): self._yerler içinde yer.bos olanları yield et.
        """
        raise NotImplementedError

    @property
    def doluluk_orani(self) -> float:
        """0.0 (tamamen boş) ile 1.0 (tamamen dolu) arası.

        TODO (Burhan)
        """
        raise NotImplementedError
