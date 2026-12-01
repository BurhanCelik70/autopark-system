"""Muhammet'in testleri: python -m pytest tests/test_kuyruk_rapor.py"""
from datetime import datetime

import pytest

from kuyruk_rapor import BeklemeKuyrugu, gunluk_rapor, saatlik_giris_sayisi, yogun_saatler
from simulasyon import CIKIS, GIRIS, AracOlayi


def test_kuyruk_fifo():
    k = BeklemeKuyrugu()
    for p in ("A", "B", "C"):
        k.ekle(p)
    assert len(k) == 3
    assert k.cikar() == "A"
    assert list(k) == ["B", "C"]


def test_bos_kuyruktan_cikarilamaz():
    with pytest.raises(IndexError):
        BeklemeKuyrugu().cikar()


def test_vazgec_ortadan_siler():
    k = BeklemeKuyrugu()
    for p in ("A", "B", "C"):
        k.ekle(p)
    assert k.vazgec("B")
    assert not k.vazgec("X")
    assert list(k) == ["A", "C"]
    k.vazgec("C")
    k.ekle("D")  # son işaretçisi doğru güncellenmiş mi?
    assert list(k) == ["A", "D"]


def test_saatlik_ve_yogun_saatler():
    olaylar = [
        AracOlayi(datetime(2026, 12, 1, 8, 5), GIRIS, "A"),
        AracOlayi(datetime(2026, 12, 1, 8, 30), GIRIS, "B"),
        AracOlayi(datetime(2026, 12, 1, 9, 0), CIKIS, "A"),
        AracOlayi(datetime(2026, 12, 1, 18, 0), GIRIS, "C"),
    ]
    s = saatlik_giris_sayisi(olaylar)
    assert len(s) == 24
    assert s[8] == 2 and s[9] == 0 and s[18] == 1
    assert yogun_saatler(s, n=2) == [8, 18]


def test_rapor_string_dondurur():
    r = gunluk_rapor("Test", 10, 500.0, {"Nakit": 500.0}, {h: 0 for h in range(24)}, [8], 2)
    assert isinstance(r, str) and "Test" in r
