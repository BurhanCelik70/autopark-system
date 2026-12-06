
"""Otopark kasası. Sorumlu: Sudenaz

Ders konuları: Name mangling, Duck typing,
Encapsulation ve Properties.
"""

from __future__ import annotations


class Kasa:
    def __init__(self) -> None:
        self.__toplam = 0.0
        self.__islemler: list[tuple[str, float]] = []

    def tahsil_et(self, yontem, tutar: float) -> bool:
        """Herhangi bir ödeme yöntemiyle tahsilat yapar."""

        if tutar < 0:
            return False

        basarili = yontem.ode(tutar)

        if basarili:
            self.__toplam += tutar
            self.__islemler.append(
                (type(yontem).__name__, tutar)
            )

        return basarili

    @property
    def toplam(self) -> float:
        """Kasanın toplam gelirini döndürür."""
        return self.__toplam

    @property
    def islem_sayisi(self) -> int:
        """Başarılı ödeme sayısını döndürür."""
        return len(self.__islemler)

    def yonteme_gore_toplam(self) -> dict[str, float]:
        """Ödeme yöntemlerine göre gelirleri hesaplar."""

        sonuc: dict[str, float] = {}

        for yontem, tutar in self.__islemler:
            sonuc[yontem] = sonuc.get(yontem, 0.0) + tutar

        return sonuc

