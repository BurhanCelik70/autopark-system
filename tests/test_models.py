"""Burhan'ın testleri: python -m pytest tests/test_models.py"""
import pytest

from models import Kat, Otopark, ParkYeri


def test_park_yeri_park_ve_bosalt():
    yer = ParkYeri("K1-01", 1)
    assert yer.bos
    yer.park_et("34 ABC 123")
    assert not yer.bos
    assert yer.bosalt() == "34 ABC 123"
    assert yer.bos


def test_dolu_yere_park_edilemez():
    yer = ParkYeri("K1-01", 1)
    yer.park_et("34 ABC 123")
    with pytest.raises(ValueError):
        yer.park_et("06 XYZ 999")


def test_kat_doluluk_orani():
    kat = Kat(1, 4)
    next(iter(kat)).park_et("34 A 1")
    assert kat.doluluk_orani == 0.25
    assert len(list(kat.bos_yerler())) == 3


def test_otopark_iterator_sadece_bos_yerleri_gezer():
    otopark = Otopark("Test", kat_sayisi=2, kat_basi_yer=3)
    otopark.arac_park_et("34 A 1")
    bos = list(otopark)
    assert len(bos) == 5
    assert all(yer.bos for yer in bos)


def test_otopark_dolunca_none_doner():
    otopark = Otopark("Test", kat_sayisi=1, kat_basi_yer=2)
    otopark.arac_park_et("34 A 1")
    otopark.arac_park_et("34 A 2")
    assert otopark.dolu_mu()
    assert otopark.arac_park_et("34 A 3") is None


def test_arac_cikar_ve_bul():
    otopark = Otopark("Test", kat_sayisi=1, kat_basi_yer=2)
    otopark.arac_park_et("34 A 1")
    assert otopark.bul("34 A 1") is not None
    otopark.arac_cikar("34 A 1")
    assert otopark.bul("34 A 1") is None
    with pytest.raises(KeyError):
        otopark.arac_cikar("34 A 1")
