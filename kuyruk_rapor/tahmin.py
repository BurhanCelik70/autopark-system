"""Saatlik giriş taleplerini sayar ve yoğun saatleri bulur."""


def saatlik_giris_sayisi(olaylar):
    sayilar = {}
    for saat in range(24):
        sayilar[saat] = 0

    for olay in olaylar:
        if olay.tip == "giris":
            saat = olay.zaman.hour
            sayilar[saat] += 1
    return sayilar


def yogun_saatler(sayilar, n=3):
    if n <= 0:
        return []
    # Saatleri giriş sayılarına göre sırala.
    sirali = sorted(sayilar, key=sayilar.get, reverse=True)
    return sirali[:n]
