"""Otopark yönetimi. Sorumlu: Burhan

DERS KONUSU: Iterator
    for yer in otopark:  -> sadece BOŞ yerleri gezer
"""
from __future__ import annotations

from collections.abc import Iterator

from .kat import Kat
from .park_yeri import ParkYeri


class BosYerIterator:
    """Otoparktaki boş yerleri kat kat, sırayla gezen iterator.

    Bunu generator ile 2 satırda da yazabilirdim ama derste gördüğümüz
    iterator protokolünü (__iter__ + __next__ + StopIteration) açıkça
    göstermek için ayrı bir sınıf olarak yazdım.
    """

    def __init__(self, katlar: list[Kat]) -> None:
        self._katlar = katlar
        # Iterator kaldığı yeri hatırlamak zorunda, bu yüzden iki sayaç
        # tutuyorum: hangi kattayım ve o katın kaçıncı yerindeyim.
        self._kat_i = 0
        self._yer_i = 0

    def __iter__(self) -> BosYerIterator:
        # Iterator'ın kendisi de iterable olmalı, o yüzden self döndürüyorum.
        # Bu sayede for döngüsüne direkt verilebiliyor.
        return self

    def __next__(self) -> ParkYeri:
        # Her çağrıldığında bir sonraki BOŞ yeri bulup döndürüyor.
        while self._kat_i < len(self._katlar):
            yerler = self._katlar[self._kat_i]._yerler
            while self._yer_i < len(yerler):
                yer = yerler[self._yer_i]
                self._yer_i += 1  # bir sonraki çağrıda buradan devam etsin
                if yer.bos:
                    return yer
            # Bu katta boş yer kalmadı, bir üst kata geçip sayacı sıfırlıyorum
            self._kat_i += 1
            self._yer_i = 0
        # Bütün katlar bitti. StopIteration fırlatınca for döngüsü
        # bunu yakalayıp kendiliğinden bitiyor.
        raise StopIteration


class Otopark:
    def __init__(self, ad: str, kat_sayisi: int, kat_basi_yer: int) -> None:
        if kat_sayisi < 1:
            raise ValueError("Otoparkta en az 1 kat olmalı")
        self.ad = ad
        self.katlar = [Kat(no, kat_basi_yer) for no in range(1, kat_sayisi + 1)]
        # Plaka -> park yeri sözlüğü. İlk başta bul() fonksiyonu her seferinde
        # bütün katları tek tek geziyordu. Sözlükle araç direkt bulunuyor (O(1)),
        # büyük otoparkta çok daha hızlı.
        self._plaka_yer: dict[str, ParkYeri] = {}

    def __iter__(self) -> Iterator[ParkYeri]:
        # Her for döngüsünde YENİ bir iterator veriyorum. Aynı iterator'ı
        # tekrar kullansaydım ikinci döngü boş dönerdi çünkü sayaçları bitmiş olurdu.
        return BosYerIterator(self.katlar)

    @property
    def kapasite(self) -> int:
        return sum(len(kat) for kat in self.katlar)

    @property
    def bos_yer_sayisi(self) -> int:
        # Bütün yerleri saymak yerine kapasiteden içerideki araç sayısını
        # çıkarıyorum, sözlük sayesinde bu çok kolay oldu.
        return self.kapasite - len(self._plaka_yer)

    def dolu_mu(self) -> bool:
        # main.py bunu kullanıyor: doluysa araç bekleme sırasına giriyor
        return self.bos_yer_sayisi == 0

    def arac_park_et(self, plaka: str) -> ParkYeri | None:
        # Aynı plaka iki kez girerse kayıtlar karışır, engelledim
        if plaka in self._plaka_yer:
            raise ValueError(f"{plaka} zaten otoparkta")
        # Kendi iterator'ımı burada kullanıyorum: next() ile ilk boş yeri
        # alıyorum. Boş yer yoksa StopIteration yerine None dönüyor.
        yer = next(iter(self), None)
        if yer is None:
            return None  # otopark dolu, araç sıraya girecek
        yer.park_et(plaka)
        self._plaka_yer[plaka] = yer
        return yer

    def arac_yerlestir(self, plaka: str, yer_kod: str) -> ParkYeri:
        # Web sitesi kapanıp açıldığında veritabanındaki araçları
        # eski yerlerine geri koymak için ekledim. arac_park_et ilk boş
        # yeri seçiyor, burada ise belirli bir yere koymam gerekiyordu.
        if plaka in self._plaka_yer:
            raise ValueError(f"{plaka} zaten otoparkta")
        for kat in self.katlar:
            for yer in kat:
                if yer.kod == yer_kod:
                    yer.park_et(plaka)
                    self._plaka_yer[plaka] = yer
                    return yer
        raise KeyError(f"{yer_kod} diye bir park yeri yok")

    def arac_cikar(self, plaka: str) -> ParkYeri:
        # pop ile hem sözlükten siliyorum hem yeri alıyorum
        yer = self._plaka_yer.pop(plaka, None)
        if yer is None:
            raise KeyError(f"{plaka} otoparkta değil")
        yer.bosalt()
        return yer

    def bul(self, plaka: str) -> ParkYeri | None:
        # .get() araç yoksa hata vermek yerine None döndürüyor
        return self._plaka_yer.get(plaka)

    def durum_ozeti(self) -> dict[int, float]:
        # Rapor ve arayüz kısmı için: {kat_no: doluluk_orani}
        return {kat.no: kat.doluluk_orani for kat in self.katlar}

    def __repr__(self) -> str:
        return f"Otopark({self.ad}, {self.bos_yer_sayisi}/{self.kapasite} boş)"
