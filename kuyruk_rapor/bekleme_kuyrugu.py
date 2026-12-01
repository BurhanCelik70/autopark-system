"""Otopark doluyken bekleyen araç sırası. Sorumlu: Muhammet

DERS KONUSU: Linked list
Python list veya deque KULLANMADAN, Dugum sınıfıyla tek yönlü bağlı liste.
Sona ekleme ve baştan çıkarma O(1) olmalı (bas ve son işaretçileri tut).
"""
from __future__ import annotations

from collections.abc import Iterator


class Dugum:
    def __init__(self, plaka: str) -> None:
        self.plaka = plaka
        self.sonraki: Dugum | None = None


class BeklemeKuyrugu:
    def __init__(self) -> None:
        self._bas: Dugum | None = None
        self._son: Dugum | None = None
        self._boyut = 0

    def ekle(self, plaka: str) -> None:
        """Sıranın SONUNA ekler. TODO (Muhammet)"""
        raise NotImplementedError

    def cikar(self) -> str:
        """Sıranın BAŞINDAKİ plakayı çıkarıp döndürür.

        TODO (Muhammet): kuyruk boşsa IndexError fırlat.
        """
        raise NotImplementedError

    def vazgec(self, plaka: str) -> bool:
        """Beklemekten vazgeçen aracı sıranın ORTASINDAN siler.
        Bulursa True, bulamazsa False. TODO (Muhammet)"""
        raise NotImplementedError

    def bos_mu(self) -> bool:
        return self._boyut == 0

    def __len__(self) -> int:
        return self._boyut

    def __iter__(self) -> Iterator[str]:
        """Baştan sona plakaları gezer. TODO (Muhammet)"""
        raise NotImplementedError
