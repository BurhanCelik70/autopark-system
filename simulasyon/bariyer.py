"""Bariyer ve giriş-çıkış plaka eşleştirme. Sorumlu: Ege"""
from __future__ import annotations

from datetime import datetime


class Bariyer:
    def __init__(self, ad: str) -> None:
        self.ad = ad
        self._acik = False
        self.gecis_sayisi = 0

    @property
    def acik(self) -> bool:
        return self._acik

    def ac(self) -> None:
        """Bariyeri açar ve geçiş sayısını artırır."""
        self._acik = True
        self.gecis_sayisi += 1

    def kapat(self) -> None:
        """Bariyeri kapatır."""
        self._acik = False


class PlakaKayitlari:
    """Araçların giriş zamanını tutar ve kalış süresini hesaplar."""

    def __init__(self) -> None:
        self._iceridekiler: dict[str, datetime] = {}

    def giris_kaydet(self, plaka: str, zaman: datetime) -> None:
        if plaka in self._iceridekiler:
            raise ValueError("Bu araç zaten otoparkta.")

        self._iceridekiler[plaka] = zaman

    def cikis_kaydet(self, plaka: str, zaman: datetime) -> int:
        if plaka not in self._iceridekiler:
            raise KeyError(plaka)

        giris_zamani = self._iceridekiler.pop(plaka)
        sure = zaman - giris_zamani

        return int(sure.total_seconds() / 60)

    def iceride_mi(self, plaka: str) -> bool:
        return plaka in self._iceridekiler

    def __len__(self) -> int:
        return len(self._iceridekiler)
