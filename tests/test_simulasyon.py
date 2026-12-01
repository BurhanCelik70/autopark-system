"""Ege'nin testleri: python -m pytest tests/test_simulasyon.py"""
import types
from datetime import datetime, timedelta

import pytest

from simulasyon import CIKIS, GIRIS, Bariyer, PlakaKayitlari, gunluk_olaylar

GUN = datetime(2026, 12, 1)


def test_gunluk_olaylar_generator_dondurur():
    assert isinstance(gunluk_olaylar(GUN, seed=1), types.GeneratorType)


def test_olaylar_zaman_sirali():
    zamanlar = [o.zaman for o in gunluk_olaylar(GUN, seed=1)]
    assert zamanlar == sorted(zamanlar)
    assert len(zamanlar) > 0


def test_her_giris_icin_bir_cikis_var():
    olaylar = list(gunluk_olaylar(GUN, seed=1))
    girisler = [o.plaka for o in olaylar if o.tip == GIRIS]
    cikislar = [o.plaka for o in olaylar if o.tip == CIKIS]
    assert sorted(girisler) == sorted(cikislar)


def test_ayni_seed_ayni_gun():
    assert list(gunluk_olaylar(GUN, seed=5)) == list(gunluk_olaylar(GUN, seed=5))


def test_bariyer():
    b = Bariyer("Giriş")
    b.ac()
    assert b.acik and b.gecis_sayisi == 1
    b.kapat()
    assert not b.acik


def test_plaka_kayit_sure_hesabi():
    k = PlakaKayitlari()
    k.giris_kaydet("34 A 1", GUN)
    assert k.iceride_mi("34 A 1")
    assert k.cikis_kaydet("34 A 1", GUN + timedelta(minutes=95)) == 95
    assert not k.iceride_mi("34 A 1")


def test_kayitsiz_plaka_cikamaz():
    with pytest.raises(KeyError):
        PlakaKayitlari().cikis_kaydet("34 A 1", GUN)
