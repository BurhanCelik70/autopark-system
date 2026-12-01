"""Gün sonu raporu. Sorumlu: Muhammet"""
from __future__ import annotations


def gunluk_rapor(
    otopark_adi: str,
    toplam_giris: int,
    toplam_gelir: float,
    yonteme_gore: dict[str, float],
    saatlik: dict[int, int],
    yogun: list[int],
    kuyrukta_bekleyen_max: int,
) -> str:
    """Konsola basılacak raporu string olarak döndürür.

    TODO (Muhammet): Okunaklı bir tablo hazırla. Örnek:

    ===== ABC Otopark - Günlük Rapor =====
    Toplam giriş      : 182
    Toplam gelir      : 7.450,00 TL
      Nakit           : 2.100,00 TL
      KrediKarti      : 5.350,00 TL
    En yoğun saatler  : 08:00, 18:00, 17:00
    Maks. bekleyen    : 6 araç

    Saatlik giriş:
    08:00 ██████████████ 14
    ...
    """
    raise NotImplementedError
