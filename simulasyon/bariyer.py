"""Bariyer ve giriş-çıkış plaka eşleştirme. Sorumlu: Ege"""
from __future__ import annotations

from datetime import datetime


class Bariyer:
    def __init__(self, ad: str) -> None:
        self.ad = ad  # "Giriş" / "Çıkış"
        self._acik = False
        self.gecis_sayisi = 0

    @property
    def acik(self) -> bool:
        return self._acik

    def ac(self) -> None:
        """TODO (Ege): bariyeri aç, gecis_sayisi'ni 1 artır."""
        raise NotImplementedError

    def kapat(self) -> None:
        """TODO (Ege)"""
        raise NotImplementedError


class PlakaKayitlari:
    """İçerideki araçların giriş zamanını tutar, çıkışta süreyi hesaplar."""

    def __init__(self) -> None:
        self._iceridekiler: dict[str, datetime] = {}

    def giris_kaydet(self, plaka: str, zaman: datetime) -> None:
        """TODO (Ege): aynı plaka zaten içerideyse ValueError fırlat."""
        raise NotImplementedError

    def cikis_kaydet(self, plaka: str, zaman: datetime) -> int:
        """Kaydı siler ve kalış süresini DAKİKA olarak döndürür.

        TODO (Ege): plaka kayıtlı değilse KeyError fırlat.
        """
        raise NotImplementedError

    def iceride_mi(self, plaka: str) -> bool:
        return plaka in self._iceridekiler

    def __len__(self) -> int:
        return len(self._iceridekiler)
