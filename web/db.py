"""SQLite veritabanı katmanı. Sorumlu: Burhan

Python çekirdeği (models, odeme...) her şeyi bellekte tutuyor. Site kapanınca
kayıtlar kaybolmasın diye aktif araçları, bekleme sırasını, tamamlanan
işlemleri ve ayarları burada saklıyoruz.
"""
from __future__ import annotations

import sqlite3
from datetime import date, datetime

VARSAYILAN_AYARLAR = {
    "ad": "Yeditepe Otopark",
    "kat_sayisi": "3",
    "kat_basi_yer": "12",
    "saatlik_ucret": "50",
    "ilk_ucretsiz_dk": "15",
    "gunluk_tavan": "400",
}

SEMA = """
CREATE TABLE IF NOT EXISTS ayarlar (anahtar TEXT PRIMARY KEY, deger TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS aktif (
    plaka TEXT PRIMARY KEY, yer_kod TEXT NOT NULL,
    giris TEXT NOT NULL, abone INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS kuyruk (
    id INTEGER PRIMARY KEY AUTOINCREMENT, plaka TEXT UNIQUE NOT NULL,
    abone INTEGER NOT NULL DEFAULT 0, zaman TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS islemler (
    id INTEGER PRIMARY KEY AUTOINCREMENT, plaka TEXT NOT NULL, yer_kod TEXT,
    giris TEXT NOT NULL, cikis TEXT NOT NULL, sure_dk INTEGER NOT NULL,
    ucret REAL NOT NULL, yontem TEXT NOT NULL, abone INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS meta (anahtar TEXT PRIMARY KEY, deger TEXT NOT NULL);
"""


class Veritabani:
    def __init__(self, yol: str) -> None:
        # check_same_thread=False: Flask her isteği farklı thread'de
        # işleyebiliyor. Erişimi servis katmanındaki kilit (Lock) sıraya koyuyor.
        self.baglanti = sqlite3.connect(yol, check_same_thread=False)
        self.baglanti.row_factory = sqlite3.Row
        self.baglanti.executescript(SEMA)
        for k, v in VARSAYILAN_AYARLAR.items():
            self.baglanti.execute(
                "INSERT OR IGNORE INTO ayarlar VALUES (?, ?)", (k, v)
            )
        self.baglanti.commit()

    def _yaz(self, sql: str, params: tuple = ()) -> None:
        self.baglanti.execute(sql, params)
        self.baglanti.commit()

    # ---- ayarlar ----
    def ayarlar(self) -> dict[str, str]:
        return {r["anahtar"]: r["deger"] for r in self.baglanti.execute("SELECT * FROM ayarlar")}

    def ayar_kaydet(self, degerler: dict[str, str]) -> None:
        for k, v in degerler.items():
            self.baglanti.execute("INSERT OR REPLACE INTO ayarlar VALUES (?, ?)", (k, str(v)))
        self.baglanti.commit()

    # ---- aktif araçlar ----
    def aktif_araclar(self) -> list[sqlite3.Row]:
        return list(self.baglanti.execute("SELECT * FROM aktif ORDER BY giris"))

    def aktif_bul(self, plaka: str) -> sqlite3.Row | None:
        return self.baglanti.execute("SELECT * FROM aktif WHERE plaka = ?", (plaka,)).fetchone()

    def aktif_ekle(self, plaka: str, yer_kod: str, giris: datetime, abone: bool) -> None:
        self._yaz("INSERT INTO aktif VALUES (?, ?, ?, ?)", (plaka, yer_kod, giris.isoformat(), int(abone)))

    def aktif_sil(self, plaka: str) -> None:
        self._yaz("DELETE FROM aktif WHERE plaka = ?", (plaka,))

    # ---- bekleme sırası ----
    def kuyruk_listesi(self) -> list[sqlite3.Row]:
        return list(self.baglanti.execute("SELECT * FROM kuyruk ORDER BY id"))

    def kuyruk_bul(self, plaka: str) -> sqlite3.Row | None:
        return self.baglanti.execute("SELECT * FROM kuyruk WHERE plaka = ?", (plaka,)).fetchone()

    def kuyruk_ekle(self, plaka: str, abone: bool, zaman: datetime) -> None:
        self._yaz("INSERT INTO kuyruk (plaka, abone, zaman) VALUES (?, ?, ?)",
                  (plaka, int(abone), zaman.isoformat()))

    def kuyruk_sil(self, plaka: str) -> None:
        self._yaz("DELETE FROM kuyruk WHERE plaka = ?", (plaka,))

    # ---- tamamlanan işlemler ----
    def islem_ekle(self, plaka: str, yer_kod: str, giris: datetime, cikis: datetime,
                   sure_dk: int, ucret: float, yontem: str, abone: bool) -> None:
        self._yaz(
            "INSERT INTO islemler (plaka, yer_kod, giris, cikis, sure_dk, ucret, yontem, abone)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (plaka, yer_kod, giris.isoformat(), cikis.isoformat(), sure_dk, ucret, yontem, int(abone)),
        )

    def gunun_islemleri(self, gun: date) -> list[sqlite3.Row]:
        return list(self.baglanti.execute(
            "SELECT * FROM islemler WHERE substr(cikis, 1, 10) = ? ORDER BY cikis", (gun.isoformat(),)
        ))

    def gunun_girisleri(self, gun: date) -> list[datetime]:
        """O gün içeri giren tüm araçların giriş zamanı (çıkmış + hâlâ içeride)."""
        g = gun.isoformat()
        satirlar = self.baglanti.execute(
            "SELECT giris FROM islemler WHERE substr(giris, 1, 10) = ?"
            " UNION ALL SELECT giris FROM aktif WHERE substr(giris, 1, 10) = ?", (g, g)
        )
        return [datetime.fromisoformat(r["giris"]) for r in satirlar]

    def son_islemler(self, adet: int = 10) -> list[sqlite3.Row]:
        return list(self.baglanti.execute("SELECT * FROM islemler ORDER BY id DESC LIMIT ?", (adet,)))

    # ---- küçük sayaçlar (günlük maks. kuyruk gibi) ----
    def meta_al(self, anahtar: str, varsayilan: str = "0") -> str:
        r = self.baglanti.execute("SELECT deger FROM meta WHERE anahtar = ?", (anahtar,)).fetchone()
        return r["deger"] if r else varsayilan

    def meta_yaz(self, anahtar: str, deger: str) -> None:
        self._yaz("INSERT OR REPLACE INTO meta VALUES (?, ?)", (anahtar, deger))

    def hareketleri_sifirla(self) -> None:
        """Ayarlar hariç her şeyi siler (simülasyon öncesi)."""
        self.baglanti.executescript("DELETE FROM aktif; DELETE FROM kuyruk; DELETE FROM islemler; DELETE FROM meta;")
        self.baglanti.commit()
