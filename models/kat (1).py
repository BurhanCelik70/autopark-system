"""Otoparkın bir katı. Sorumlu: Burhan"""
from __future__ import annotations

from collections.abc import Iterator

from .park_yeri import ParkYeri


class Kat:
    def __init__(self, no: int, yer_sayisi: int) -> None:
        # 0 yerli kat olursa doluluk oranında sıfıra bölme hatası çıkıyordu,
        # baştan engelledim.
        if yer_sayisi < 1:
            raise ValueError("Bir katta en az 1 park yeri olmalı")
        self.no = no
        # Yerleri list comprehension ile tek seferde oluşturdum.
        # {i:02d} sayesinde K1-01, K1-02... şeklinde düzgün sıralanıyor.
        self._yerler = [ParkYeri(f"K{no}-{i:02d}", no) for i in range(1, yer_sayisi + 1)]

    def __iter__(self) -> Iterator[ParkYeri]:
        # for yer in kat: yazınca katın tüm yerlerini gezebilmek için.
        # Listenin kendi iterator'ını döndürmek yeterli oldu.
        return iter(self._yerler)

    def __len__(self) -> int:
        # len(kat) ile kapasiteyi alabilmek için
        return len(self._yerler)

    def bos_yerler(self) -> Iterator[ParkYeri]:
        # Burada generator kullandım: boş yerleri önce bir listeye
        # doldurmak yerine tek tek yield ediyor. İlk boş yeri bulmak
        # istediğimizde bütün katı taramadan duruyor, daha verimli.
        for yer in self._yerler:
            if yer.bos:
                yield yer

    @property
    def dolu_sayisi(self) -> int:
        return sum(1 for yer in self._yerler if not yer.bos)

    @property
    def doluluk_orani(self) -> float:
        # 0.0 = tamamen boş, 1.0 = tamamen dolu. Yüzde yerine oran
        # tuttum, rapor kısmı istediği gibi yüzdeye çevirebilir.
        return self.dolu_sayisi / len(self._yerler)

    def __repr__(self) -> str:
        return f"Kat({self.no}, {self.dolu_sayisi}/{len(self)} dolu)"
