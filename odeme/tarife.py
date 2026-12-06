
"""Süreye göre ücret hesabı. Sorumlu: Sudenaz"""

from __future__ import annotations
import math

ILK_UCRETSIZ_DK = 15
SAATLIK_UCRET = 50.0
GUNLUK_TAVAN = 400.0


def ucret_hesapla(sure_dk: int, abone: bool = False) -> float:
    """Kalış süresine göre ücreti TL olarak döndürür."""

    if sure_dk < 0:
        raise ValueError("Park süresi negatif olamaz.")

    if abone:
        return 0.0

    if sure_dk <= ILK_UCRETSIZ_DK:
        return 0.0

    saat = math.ceil(sure_dk / 60)
    ucret = saat * SAATLIK_UCRET

    return min(ucret, GUNLUK_TAVAN)

