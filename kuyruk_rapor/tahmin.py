"""Yoğun saat ve doluluk tahmini. Sorumlu: Muhammet

Simülasyon olaylarından (simulasyon.AracOlayi) hangi saatlerin yoğun olduğunu çıkarır.
Bonus fikir: Birkaç farklı seed ile birkaç gün simüle edip ortalamasını almak.
"""
from __future__ import annotations

from collections.abc import Iterable


def saatlik_giris_sayisi(olaylar: Iterable) -> dict[int, int]:
    """{saat: giriş sayısı} sözlüğü. 0-23 arası tüm saatler olmalı.

    TODO (Muhammet): sadece olay.tip == "giris" olanları say,
    olay.zaman.hour ile saati al.
    """
    raise NotImplementedError


def yogun_saatler(sayilar: dict[int, int], n: int = 3) -> list[int]:
    """En yoğun n saati çoktan aza sıralı döndürür. TODO (Muhammet)"""
    raise NotImplementedError
