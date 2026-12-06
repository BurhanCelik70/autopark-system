
"""Ödeme yöntemleri. Sorumlu: Sudenaz

Ders konuları: Duck typing, Name mangling,
Encapsulation ve Properties.
"""

from __future__ import annotations


class Nakit:
    def __init__(self, verilen: float) -> None:
        self.verilen = verilen
        self.para_ustu = 0.0

    def ode(self, tutar: float) -> bool:
        """Nakit ödeme ve para üstü hesabı."""

        self.para_ustu = 0.0

        if tutar < 0 or self.verilen < tutar:
            return False

        self.para_ustu = self.verilen - tutar
        return True


class KrediKarti:
    def __init__(self, kart_no: str, limit: float) -> None:
        self.__kart_no = kart_no
        self.__limit = limit

    @property
    def maskeli_no(self) -> str:
        """Kart numarasının sadece son dört hanesini gösterir."""
        return "**** **** **** " + self.__kart_no[-4:]

    def ode(self, tutar: float) -> bool:
        """Kart limitini kontrol eder ve ödemeyi gerçekleştirir."""

        if tutar < 0 or self.__limit < tutar:
            return False

        self.__limit -= tutar
        return True


class Abonelik:
    def __init__(self, abone_no: str, aktif: bool = True) -> None:
        self.abone_no = abone_no
        self.aktif = aktif

    def ode(self, tutar: float) -> bool:
        """Aktif abonelerin ücretsiz geçişini sağlar."""

        if tutar < 0:
            return False

        return self.aktif

