"""Otopark kasası. Sorumlu: Sudenaz

DERS KONUSU: Name mangling (__toplam, __islemler dışarıdan değiştirilemez)
DERS KONUSU: Duck typing (tahsil_et ödeme yönteminin tipine bakmaz)
"""
from __future__ import annotations


class Kasa:
    def __init__(self) -> None:
        self.__toplam = 0.0
        self.__islemler: list[tuple[str, float]] = []  # (yöntem adı, tutar)

    def tahsil_et(self, yontem, tutar: float) -> bool:
        """Herhangi bir ödeme yöntemiyle tahsilat yapar.

        TODO (Sudenaz):
        - isinstance KULLANMA, direkt yontem.ode(tutar) çağır (duck typing)
        - Başarılıysa __toplam'a ekle, __islemler'e
          (type(yontem).__name__, tutar) ekle
        - Sonucu (True/False) döndür
        """
        raise NotImplementedError

    @property
    def toplam(self) -> float:
        return self.__toplam

    @property
    def islem_sayisi(self) -> int:
        return len(self.__islemler)

    def yonteme_gore_toplam(self) -> dict[str, float]:
        """{"Nakit": 350.0, "KrediKarti": 900.0, ...} TODO (Sudenaz)"""
        raise NotImplementedError
