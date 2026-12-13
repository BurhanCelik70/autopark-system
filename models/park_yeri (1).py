"""Tek bir park yeri. Sorumlu: Burhan

Park yerindeki sensörü temsil eder: plaka varsa dolu, yoksa boş.
"""
from __future__ import annotations


class ParkYeri:
    def __init__(self, kod: str, kat_no: int) -> None:
        self.kod = kod  # "K1-05" gibi, rapor ve ekranda okunabilir olsun diye
        self.kat_no = kat_no
        # Ayrı bir dolu/boş değişkeni tutmadım, plaka varsa zaten dolu demek.
        # Böylece iki değişkenin birbiriyle çelişmesi ihtimali kalmıyor.
        self.plaka: str | None = None

    @property
    def bos(self) -> bool:
        # Sensör okuması gibi düşündüm. Property yaptım ki dışarıdan
        # yer.bos diye değişken gibi okunsun ama kimse elle değiştiremesin.
        return self.plaka is None

    def park_et(self, plaka: str) -> None:
        # Dolu yere ikinci araç park ederse sessizce üstüne yazmasın,
        # hata versin istedim. Yoksa simülasyonda araç kaybolurdu.
        if not self.bos:
            raise ValueError(f"{self.kod} dolu ({self.plaka}), {plaka} park edemez")
        self.plaka = plaka

    def bosalt(self) -> str:
        # Çıkan aracın plakasını geri döndürüyorum, çıkışta ücret
        # hesabında hangi aracın çıktığını bilmek gerekiyor.
        if self.bos:
            raise ValueError(f"{self.kod} zaten boş")
        plaka, self.plaka = self.plaka, None  # tek satırda hem al hem sıfırla
        return plaka

    def __repr__(self) -> str:
        # Debug yaparken print(yer) yazınca anlamlı bir şey görmek için
        durum = "BOŞ" if self.bos else self.plaka
        return f"ParkYeri({self.kod}, {durum})"
