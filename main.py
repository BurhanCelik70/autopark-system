"""Otonom Otopark Yönetimi - bir günlük simülasyon demosu.

Çalıştırma:
    python main.py
    python main.py --seed 7 --kat 3 --yer 10

Herkesin modülü burada birleşiyor. Kendi kısmınızı bitirmeden burası çalışmaz,
o yüzden önce kendi testlerinizi geçirin (pytest).
"""
from __future__ import annotations

import argparse
import math
import random
from datetime import datetime

from models import Otopark
from simulasyon import GIRIS, Bariyer, PlakaKayitlari, gunluk_olaylar
from odeme import Abonelik, Kasa, KrediKarti, Nakit, ucret_hesapla
from kuyruk_rapor import BeklemeKuyrugu, gunluk_rapor, saatlik_giris_sayisi, yogun_saatler


def odeme_yontemi_sec(abone: bool, tutar: float, rng: random.Random):
    """Aracın ödeme yöntemini rastgele seçer. Kasa hangisi olduğunu bilmez."""
    if abone:
        return Abonelik(abone_no=f"AB-{rng.randint(1000, 9999)}")
    if rng.random() < 0.4:
        return Nakit(verilen=math.ceil(tutar / 100) * 100 or 100)
    return KrediKarti(kart_no=str(rng.randint(10**15, 10**16 - 1)), limit=10_000)


def simule_et(seed: int, kat: int, yer: int, detay: bool) -> str:
    rng = random.Random(seed)
    otopark = Otopark("Yeditepe Otopark", kat_sayisi=kat, kat_basi_yer=yer)
    giris_bariyer, cikis_bariyer = Bariyer("Giriş"), Bariyer("Çıkış")
    kayitlar = PlakaKayitlari()
    kuyruk = BeklemeKuyrugu()
    kasa = Kasa()
    aboneler: dict[str, bool] = {}
    olaylar = []
    max_kuyruk = 0

    def iceri_al(plaka: str, zaman: datetime) -> None:
        giris_bariyer.ac()
        yer_ = otopark.arac_park_et(plaka)
        kayitlar.giris_kaydet(plaka, zaman)
        giris_bariyer.kapat()
        if detay:
            print(f"{zaman:%H:%M}  GİRİŞ  {plaka:<12} -> {yer_.kod}")

    for olay in gunluk_olaylar(datetime.now(), seed=seed):
        olaylar.append(olay)
        aboneler[olay.plaka] = olay.abone

        if olay.tip == GIRIS:
            if otopark.dolu_mu():
                kuyruk.ekle(olay.plaka)
                max_kuyruk = max(max_kuyruk, len(kuyruk))
                if detay:
                    print(f"{olay.zaman:%H:%M}  DOLU   {olay.plaka:<12} sıraya girdi ({len(kuyruk)})")
            else:
                iceri_al(olay.plaka, olay.zaman)
            continue

        # ÇIKIŞ
        if not kayitlar.iceride_mi(olay.plaka):
            kuyruk.vazgec(olay.plaka)  # hiç giremeden gitti
            continue

        sure = kayitlar.cikis_kaydet(olay.plaka, olay.zaman)
        ucret = ucret_hesapla(sure, abone=olay.abone)
        kasa.tahsil_et(odeme_yontemi_sec(olay.abone, ucret, rng), ucret)
        cikis_bariyer.ac()
        otopark.arac_cikar(olay.plaka)
        cikis_bariyer.kapat()
        if detay:
            print(f"{olay.zaman:%H:%M}  ÇIKIŞ  {olay.plaka:<12} {sure} dk, {ucret:.0f} TL")

        if not kuyruk.bos_mu():
            iceri_al(kuyruk.cikar(), olay.zaman)

    saatlik = saatlik_giris_sayisi(olaylar)
    return gunluk_rapor(
        otopark_adi=otopark.ad,
        toplam_giris=giris_bariyer.gecis_sayisi,
        toplam_gelir=kasa.toplam,
        yonteme_gore=kasa.yonteme_gore_toplam(),
        saatlik=saatlik,
        yogun=yogun_saatler(saatlik),
        kuyrukta_bekleyen_max=max_kuyruk,
    )


def main() -> None:
    p = argparse.ArgumentParser(description="Otonom Otopark simülasyonu")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--kat", type=int, default=3)
    p.add_argument("--yer", type=int, default=10, help="kat başına park yeri")
    p.add_argument("--sessiz", action="store_true", help="olayları yazdırma")
    args = p.parse_args()
    print(simule_et(args.seed, args.kat, args.yer, detay=not args.sessiz))


if __name__ == "__main__":
    main()
