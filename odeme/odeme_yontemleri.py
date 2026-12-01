"""Ödeme yöntemleri. Sorumlu: Sudenaz

DERS KONUSU: Duck typing
Bu sınıflar ortak bir üst sınıftan TÜREMEZ. Hepsinin sadece aynı isimde
ode(tutar) -> bool metodu vardır. Kasa da tipine bakmadan ode() çağırır.

DERS KONUSU: Name mangling
Kart numarası gibi hassas bilgiler self.__kart_no şeklinde saklanır.
Dışarıdan kart.__kart_no ile erişilemez (Python adı _KrediKarti__kart_no yapar).
"""
from __future__ import annotations


class Nakit:
    def __init__(self, verilen: float) -> None:
        self.verilen = verilen
        self.para_ustu = 0.0

    def ode(self, tutar: float) -> bool:
        """TODO (Sudenaz): verilen yetiyorsa para_ustu hesapla, True döndür.
        Yetmiyorsa False."""
        raise NotImplementedError


class KrediKarti:
    def __init__(self, kart_no: str, limit: float) -> None:
        self.__kart_no = kart_no
        self.__limit = limit

    @property
    def maskeli_no(self) -> str:
        """Ekranda gösterilecek hali: **** **** **** 1234"""
        return "**** **** **** " + self.__kart_no[-4:]

    def ode(self, tutar: float) -> bool:
        """TODO (Sudenaz): limit yetiyorsa limitten düş, True. Yoksa False."""
        raise NotImplementedError


class Abonelik:
    def __init__(self, abone_no: str, aktif: bool = True) -> None:
        self.abone_no = abone_no
        self.aktif = aktif

    def ode(self, tutar: float) -> bool:
        """TODO (Sudenaz): abonelik aktifse True (aboneden ücret alınmaz)."""
        raise NotImplementedError
