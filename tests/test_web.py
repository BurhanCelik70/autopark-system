"""Web sitesi testleri: python -m pytest tests/test_web.py"""
from datetime import datetime, timedelta

import pytest

from web import create_app


@pytest.fixture
def uygulama(tmp_path):
    app = create_app({"TESTING": True, "DB_YOLU": str(tmp_path / "test.db")})
    app.extensions["servis"].ayarlari_guncelle({"kat_sayisi": 1, "kat_basi_yer": 2})
    return app


@pytest.fixture
def istemci(uygulama):
    c = uygulama.test_client()
    c.post("/giris", data={"kullanici": "admin", "sifre": "otopark123"})
    return c


def test_girissiz_erisim_engellenir(uygulama):
    c = uygulama.test_client()
    assert c.get("/").status_code == 302
    assert c.get("/api/durum").status_code == 401


def test_yanlis_sifre(uygulama):
    r = uygulama.test_client().post("/giris", data={"kullanici": "admin", "sifre": "yanlis"})
    assert "hatalı".encode() in r.data


def test_tum_sayfalar_aciliyor(istemci):
    for yol in ("/", "/arac-giris", "/cikis", "/raporlar", "/ayarlar"):
        assert istemci.get(yol).status_code == 200, yol


def test_giris_ve_panel(istemci):
    r = istemci.post("/api/giris", json={"plaka": "34abc123"})
    assert r.get_json() == {"durum": "park", "plaka": "34 ABC 123", "yer": "K1-01", "kat": 1}
    d = istemci.get("/api/durum").get_json()
    assert d["bos"] == 1 and d["katlar"][0]["yerler"][0]["plaka"] == "34 ABC 123"


def test_gecersiz_ve_tekrar_giris(istemci):
    assert istemci.post("/api/giris", json={"plaka": "abc"}).status_code == 400
    istemci.post("/api/giris", json={"plaka": "34 ABC 123"})
    assert istemci.post("/api/giris", json={"plaka": "34 ABC 123"}).status_code == 400


def test_dolu_otoparkta_sira_ve_cikista_otomatik_giris(istemci):
    for p in ("34 A 11", "34 B 22", "34 C 33"):
        son = istemci.post("/api/giris", json={"plaka": p}).get_json()
    assert son["durum"] == "sirada"
    r = istemci.post("/api/cikis", json={"plaka": "34 A 11", "yontem": "nakit", "verilen": 100}).get_json()
    assert r["siradan_giren"]["plaka"] == "34 C 33"
    assert istemci.get("/api/durum").get_json()["kuyruk"] == []


def test_ucret_ve_odeme(uygulama, istemci):
    servis = uygulama.extensions["servis"]
    servis.giris("34 ABC 123", zaman=datetime.now() - timedelta(minutes=90))
    on = istemci.post("/api/cikis/onizle", json={"plaka": "34 ABC 123"}).get_json()
    assert on["ucret"] == 100  # 90 dk -> 2 saat x 50 TL
    yetersiz = istemci.post("/api/cikis", json={"plaka": "34 ABC 123", "yontem": "nakit", "verilen": 50})
    assert yetersiz.status_code == 400
    r = istemci.post("/api/cikis", json={"plaka": "34 ABC 123", "yontem": "kart",
                                          "kart_no": "1234 5678 1234 5678"}).get_json()
    assert r["kart"].endswith("5678")
    assert istemci.get("/api/rapor").get_json()["toplam_gelir"] == 100


def test_abone_olmayan_abonelikle_odeyemez(istemci):
    istemci.post("/api/giris", json={"plaka": "34 ABC 123"})
    r = istemci.post("/api/cikis", json={"plaka": "34 ABC 123", "yontem": "abonelik"})
    assert r.status_code == 400


def test_kayitlar_yeniden_baslatinca_korunur(uygulama, tmp_path):
    uygulama.extensions["servis"].giris("06 XYZ 99")
    yeni = create_app({"TESTING": True, "DB_YOLU": str(tmp_path / "test.db")})
    assert yeni.extensions["servis"].otopark.bul("06 XYZ 99") is not None


def test_ayarlar(istemci):
    r = istemci.post("/api/ayarlar", json={"saatlik_ucret": 80}).get_json()
    assert r["saatlik_ucret"] == 80
    istemci.post("/api/giris", json={"plaka": "34 ABC 123"})
    assert istemci.post("/api/ayarlar", json={"kat_sayisi": 3}).status_code == 400


def test_simulasyon_ve_rapor(istemci):
    istemci.post("/api/ayarlar", json={"kat_sayisi": 3, "kat_basi_yer": 10})
    s = istemci.post("/api/simule", json={"seed": 7}).get_json()
    assert s["giris"] >= 0
    r = istemci.get("/api/rapor").get_json()
    assert r["toplam_cikis"] == s["cikis"]
    assert r["toplam_giris"] <= s["giris"]
    assert "Günlük Rapor" in r["metin"]
    assert istemci.get("/api/rapor/indir").status_code == 200


def test_musteri_sayfasi_girissiz_acilir_ve_plaka_gostermez(uygulama, istemci):
    istemci.post("/api/giris", json={"plaka": "34 ABC 123"})
    c = uygulama.test_client()  # giriş yapmamış sürücü
    assert c.get("/musait").status_code == 200
    r = c.get("/api/musait")
    assert r.status_code == 200
    d = r.get_json()
    assert d["bos"] == 1 and d["durum"] == "musait" and d["katlar"][0]["bos"] == 1
    assert b"34 ABC 123" not in r.data


def test_musteri_sayfasi_dolu_durumu(istemci):
    for p in ("34 A 11", "34 B 22", "34 C 33"):
        istemci.post("/api/giris", json={"plaka": p})
    d = istemci.get("/api/musait").get_json()
    assert d["durum"] == "dolu" and d["bekleyen"] == 1
