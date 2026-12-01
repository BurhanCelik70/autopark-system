"""Süreye göre ücret hesabı. Sorumlu: Sudenaz"""
from __future__ import annotations

ILK_UCRETSIZ_DK = 15
SAATLIK_UCRET = 50.0
GUNLUK_TAVAN = 400.0


def ucret_hesapla(sure_dk: int, abone: bool = False) -> float:
    """Kalış süresine göre ücreti TL olarak döndürür.

    Kurallar:
    - Aboneler 0 TL öder (aylık ücret ayrıca alınıyor)
    - İlk 15 dakika ücretsiz
    - Sonrasında BAŞLAYAN her saat için SAATLIK_UCRET
      (örn. 60 dk -> 50 TL, 61 dk -> 100 TL)
    - Ücret GUNLUK_TAVAN'ı geçemez

    TODO (Sudenaz). Negatif süre gelirse ValueError fırlat.
    """
    raise NotImplementedError
