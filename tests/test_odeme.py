"""Sudenaz'ın testleri: python -m pytest tests/test_odeme.py"""
import pytest

from odeme import Abonelik, Kasa, KrediKarti, Nakit, ucret_hesapla


@pytest.mark.parametrize(
    "sure, beklenen",
    [(10, 0), (15, 0), (60, 50), (61, 100), (180, 150), (24 * 60, 400)],
)
def test_ucret_hesapla(sure, beklenen):
    assert ucret_hesapla(sure) == beklenen


def test_abone_ucretsiz():
    assert ucret_hesapla(300, abone=True) == 0


def test_nakit_para_ustu():
    n = Nakit(100)
    assert n.ode(70)
    assert n.para_ustu == 30


def test_nakit_yetmezse_false():
    assert not Nakit(20).ode(50)


def test_kredi_karti_limit():
    kart = KrediKarti("1234567812345678", limit=100)
    assert kart.ode(80)
    assert not kart.ode(30)  # kalan limit 20


def test_name_mangling_kart_no_gizli():
    kart = KrediKarti("1234567812345678", limit=100)
    with pytest.raises(AttributeError):
        kart.__kart_no
    assert kart.maskeli_no.endswith("5678")


def test_kasa_duck_typing():
    class Kripto:  # Kasa bu sınıfı hiç tanımıyor ama ode() var
        def ode(self, tutar):
            return True

    kasa = Kasa()
    for yontem in (Nakit(100), KrediKarti("1111222233334444", 500), Abonelik("A1"), Kripto()):
        assert kasa.tahsil_et(yontem, 50)
    assert kasa.toplam == 200
    assert kasa.islem_sayisi == 4
    assert kasa.yonteme_gore_toplam()["Kripto"] == 50
