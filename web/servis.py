"""Web sitesi ile Python çekirdeği arasındaki köprü. Sorumlu: Burhan

Sitenin bütün işlemleri buradan geçer. Burada yeni iş mantığı yazmadık:
ekibin yazdığı sınıfları kullanıyoruz:
    models      -> Otopark (iterator ile boş yer bulma)       [Burhan]
    simulasyon  -> Bariyer, PlakaKayitlari, gunluk_olaylar     [Ege]
    odeme       -> ucret_hesapla, Nakit/KrediKarti/Abonelik    [Sudenaz]
    kuyruk_rapor-> BeklemeKuyrugu (linked list), tahmin, rapor [Muhammet]
Her değişiklik ayrıca SQLite'a yazılır, site yeniden başlasa da kaybolmaz.
"""
from __future__ import annotations

import math
import random
import re
import threading
from datetime import date, datetime

import odeme.tarife as tarife
from kuyruk_rapor import BeklemeKuyrugu, gunluk_rapor, saatlik_giris_sayisi, yogun_saatler
from models import Otopark
from odeme import Abonelik, Kasa, KrediKarti, Nakit, ucret_hesapla
from simulasyon import CIKIS, GIRIS, AracOlayi, Bariyer, PlakaKayitlari, gunluk_olaylar

from .db import Veritabani

class IslemHatasi(Exception):
    """Kullanıcıya gösterilecek, beklenen hatalar (dolu yer, yanlış plaka...)."""


def plaka_duzelt(plaka: str) -> str:
    """'34abc123', '34 abc  123' -> '34 ABC 123'"""
    p = re.sub(r"\s+", "", (plaka or "").upper())
    m = re.match(r"^(\d{2})([A-ZÇĞİÖŞÜ]{1,3})(\d{2,4})$", p)
    if not m:
        raise IslemHatasi("Geçersiz plaka. Örnek: 34 ABC 123")
    return " ".join(m.groups())


class OtoparkServisi:
    def __init__(self, db_yolu: str) -> None:
        self.db = Veritabani(db_yolu)
        # Aynı anda iki istek gelirse (iki görevli aynı anda giriş yaparsa)
        # aynı park yeri iki araca verilmesin diye tek kilit kullanıyoruz.
        self.kilit = threading.RLock()
        self.yukle()

    # ------------------------------------------------------------------ kurulum
    def yukle(self) -> None:
        """Ayarları uygular ve veritabanındaki durumu belleğe geri yükler."""
        with self.kilit:
            a = self.db.ayarlar()
            self._tarifeyi_uygula(a)
            self.otopark = Otopark(a["ad"], int(a["kat_sayisi"]), int(a["kat_basi_yer"]))
            self.kayitlar = PlakaKayitlari()
            self.kuyruk = BeklemeKuyrugu()
            self.kasa = Kasa()
            self.giris_bariyeri = Bariyer("Giriş")
            self.cikis_bariyeri = Bariyer("Çıkış")
            for r in self.db.aktif_araclar():
                self.otopark.arac_yerlestir(r["plaka"], r["yer_kod"])
                self.kayitlar.giris_kaydet(r["plaka"], datetime.fromisoformat(r["giris"]))
            for r in self.db.kuyruk_listesi():
                self.kuyruk.ekle(r["plaka"])

    @staticmethod
    def _tarifeyi_uygula(a: dict[str, str]) -> None:
        # ucret_hesapla() bu modül değişkenlerini okuyor, ayarlar sayfasından
        # değişen tarife anında geçerli oluyor.
        tarife.SAATLIK_UCRET = float(a["saatlik_ucret"])
        tarife.ILK_UCRETSIZ_DK = int(a["ilk_ucretsiz_dk"])
        tarife.GUNLUK_TAVAN = float(a["gunluk_tavan"])

    # ------------------------------------------------------------------ giriş
    def giris(self, plaka: str, abone: bool = False, zaman: datetime | None = None) -> dict:
        zaman = zaman or datetime.now()
        with self.kilit:
            plaka = plaka_duzelt(plaka)
            if self.kayitlar.iceride_mi(plaka):
                raise IslemHatasi(f"{plaka} zaten otoparkta")
            if self.db.kuyruk_bul(plaka):
                raise IslemHatasi(f"{plaka} zaten bekleme sırasında")

            if self.otopark.dolu_mu():
                self.kuyruk.ekle(plaka)
                self.db.kuyruk_ekle(plaka, abone, zaman)
                self._max_kuyrugu_guncelle(zaman.date())
                return {"durum": "sirada", "plaka": plaka, "sira": len(self.kuyruk)}

            return self._iceri_al(plaka, abone, zaman)

    def _iceri_al(self, plaka: str, abone: bool, zaman: datetime) -> dict:
        self.giris_bariyeri.ac()
        yer = self.otopark.arac_park_et(plaka)
        self.kayitlar.giris_kaydet(plaka, zaman)
        self.giris_bariyeri.kapat()
        self.db.aktif_ekle(plaka, yer.kod, zaman, abone)
        return {"durum": "park", "plaka": plaka, "yer": yer.kod, "kat": yer.kat_no}

    def _max_kuyrugu_guncelle(self, gun: date) -> None:
        anahtar = f"max_kuyruk_{gun.isoformat()}"
        if len(self.kuyruk) > int(self.db.meta_al(anahtar)):
            self.db.meta_yaz(anahtar, str(len(self.kuyruk)))

    def siradan_cikar(self, plaka: str) -> None:
        with self.kilit:
            plaka = plaka_duzelt(plaka)
            if not self.kuyruk.vazgec(plaka):
                raise IslemHatasi(f"{plaka} bekleme sırasında değil")
            self.db.kuyruk_sil(plaka)

    # ------------------------------------------------------------------ çıkış
    def cikis_onizle(self, plaka: str, zaman: datetime | None = None) -> dict:
        """Ödeme almadan önce süre ve ücreti gösterir."""
        zaman = zaman or datetime.now()
        with self.kilit:
            plaka = plaka_duzelt(plaka)
            r = self.db.aktif_bul(plaka)
            if r is None:
                raise IslemHatasi(f"{plaka} otoparkta değil")
            giris = datetime.fromisoformat(r["giris"])
            sure = max(0, int((zaman - giris).total_seconds() // 60))
            return {
                "plaka": plaka, "yer": r["yer_kod"], "abone": bool(r["abone"]),
                "giris": giris.strftime("%H:%M"), "sure_dk": sure,
                "ucret": ucret_hesapla(sure, abone=bool(r["abone"])),
            }

    def cikis(self, plaka: str, yontem: str, verilen: float | None = None,
              kart_no: str | None = None, zaman: datetime | None = None) -> dict:
        zaman = zaman or datetime.now()
        with self.kilit:
            bilgi = self.cikis_onizle(plaka, zaman)
            plaka, ucret = bilgi["plaka"], bilgi["ucret"]

            odeme = self._odeme_yontemi(yontem, ucret, bilgi["abone"], plaka, verilen, kart_no)
            # Duck typing: Kasa hangi sınıf geldiğine bakmıyor, sadece ode() çağırıyor
            if not self.kasa.tahsil_et(odeme, ucret):
                raise IslemHatasi("Ödeme alınamadı (tutar yetersiz veya kart limiti aşıldı)")

            giris_zamani = datetime.fromisoformat(self.db.aktif_bul(plaka)["giris"])
            sure = self.kayitlar.cikis_kaydet(plaka, zaman)
            self.cikis_bariyeri.ac()
            self.otopark.arac_cikar(plaka)
            self.cikis_bariyeri.kapat()
            self.db.aktif_sil(plaka)
            self.db.islem_ekle(plaka, bilgi["yer"], giris_zamani, zaman, sure, ucret,
                               type(odeme).__name__, bilgi["abone"])

            sonuc = {**bilgi, "sure_dk": sure, "yontem": type(odeme).__name__}
            if isinstance(odeme, Nakit):
                sonuc["para_ustu"] = odeme.para_ustu
            if isinstance(odeme, KrediKarti):
                sonuc["kart"] = odeme.maskeli_no

            # Yer boşaldı: sıradaki ilk araç otomatik içeri alınır (linked list'ten)
            if not self.kuyruk.bos_mu():
                sonraki = self.kuyruk.cikar()
                satir = self.db.kuyruk_bul(sonraki)
                self.db.kuyruk_sil(sonraki)
                sonuc["siradan_giren"] = self._iceri_al(sonraki, bool(satir["abone"]) if satir else False, zaman)
            return sonuc

    @staticmethod
    def _odeme_yontemi(yontem: str, ucret: float, abone: bool, plaka: str,
                       verilen: float | None, kart_no: str | None):
        if yontem == "nakit":
            if verilen is None:
                raise IslemHatasi("Nakit ödemede verilen tutarı girin")
            return Nakit(float(verilen))
        if yontem == "kart":
            no = re.sub(r"\D", "", kart_no or "")
            if len(no) != 16:
                raise IslemHatasi("Kart numarası 16 haneli olmalı")
            return KrediKarti(no, limit=50_000)
        if yontem == "abonelik":
            if not abone:
                raise IslemHatasi("Bu araç abone değil")
            return Abonelik(abone_no=plaka, aktif=True)
        raise IslemHatasi("Bilinmeyen ödeme yöntemi")

    # ------------------------------------------------------------------ panel
    def durum(self) -> dict:
        with self.kilit:
            simdi = datetime.now()
            aktif = {r["plaka"]: r for r in self.db.aktif_araclar()}
            katlar = []
            for kat in self.otopark.katlar:
                yerler = []
                for yer in kat:
                    y = {"kod": yer.kod, "bos": yer.bos, "plaka": yer.plaka}
                    if not yer.bos and yer.plaka in aktif:
                        g = datetime.fromisoformat(aktif[yer.plaka]["giris"])
                        y["sure_dk"] = int((simdi - g).total_seconds() // 60)
                        y["abone"] = bool(aktif[yer.plaka]["abone"])
                    yerler.append(y)
                katlar.append({"no": kat.no, "doluluk": round(kat.doluluk_orani * 100), "yerler": yerler})

            bugun = self.db.gunun_islemleri(simdi.date())
            return {
                "ad": self.otopark.ad,
                "kapasite": self.otopark.kapasite,
                "bos": self.otopark.bos_yer_sayisi,
                "dolu": self.otopark.kapasite - self.otopark.bos_yer_sayisi,
                "doluluk": round((1 - self.otopark.bos_yer_sayisi / self.otopark.kapasite) * 100),
                "katlar": katlar,
                "kuyruk": list(self.kuyruk),  # linked list'i __iter__ ile geziyoruz
                "bugun_gelir": sum(r["ucret"] for r in bugun),
                "bugun_cikis": len(bugun),
                "son_islemler": [
                    {"plaka": r["plaka"], "cikis": r["cikis"][11:16], "ucret": r["ucret"], "yontem": r["yontem"]}
                    for r in self.db.son_islemler(6)
                ],
            }

    # ------------------------------------------------------------------ müşteri
    def musaitlik(self) -> dict:
        """Herkese açık sayfa için: plaka gibi kişisel bilgi İÇERMEZ."""
        with self.kilit:
            katlar = []
            for kat in self.otopark.katlar:
                # Kat'ın bos_yerler() generator'ını sayarak boş yer sayısını buluyoruz
                bos = sum(1 for _ in kat.bos_yerler())
                katlar.append({"no": kat.no, "bos": bos, "kapasite": len(kat)})
            bos_toplam = self.otopark.bos_yer_sayisi
            oran = bos_toplam / self.otopark.kapasite
            durum = "dolu" if bos_toplam == 0 else "az" if oran <= 0.15 else "musait"
            return {
                "ad": self.otopark.ad,
                "durum": durum,
                "bos": bos_toplam,
                "kapasite": self.otopark.kapasite,
                "doluluk": round((1 - oran) * 100),
                "katlar": katlar,
                "bekleyen": len(self.kuyruk),
                "tarife": {
                    "saatlik": tarife.SAATLIK_UCRET,
                    "ucretsiz_dk": tarife.ILK_UCRETSIZ_DK,
                    "tavan": tarife.GUNLUK_TAVAN,
                },
                "guncelleme": datetime.now().strftime("%H:%M:%S"),
            }

    # ------------------------------------------------------------------ rapor
    def rapor(self, gun: date | None = None) -> dict:
        gun = gun or date.today()
        with self.kilit:
            islemler = self.db.gunun_islemleri(gun)
            yonteme_gore: dict[str, float] = {}
            for r in islemler:
                yonteme_gore[r["yontem"]] = yonteme_gore.get(r["yontem"], 0.0) + r["ucret"]
            olaylar = [AracOlayi(z, GIRIS, "") for z in self.db.gunun_girisleri(gun)]
            saatlik = saatlik_giris_sayisi(olaylar)          # Muhammet'in fonksiyonu
            yogun = yogun_saatler(saatlik) if olaylar else []
            max_kuyruk = int(self.db.meta_al(f"max_kuyruk_{gun.isoformat()}"))
            gelir = sum(r["ucret"] for r in islemler)
            return {
                "gun": gun.isoformat(),
                "toplam_giris": len(olaylar),
                "toplam_cikis": len(islemler),
                "toplam_gelir": gelir,
                "ortalama_sure": round(sum(r["sure_dk"] for r in islemler) / len(islemler)) if islemler else 0,
                "yonteme_gore": yonteme_gore,
                "saatlik": saatlik,
                "yogun_saatler": yogun,
                "max_kuyruk": max_kuyruk,
                "metin": gunluk_rapor(self.otopark.ad, len(olaylar), gelir, yonteme_gore,
                                      saatlik, yogun, max_kuyruk),
            }

    # ------------------------------------------------------------------ ayarlar
    def ayarlar(self) -> dict:
        a = self.db.ayarlar()
        return {
            "ad": a["ad"], "kat_sayisi": int(a["kat_sayisi"]), "kat_basi_yer": int(a["kat_basi_yer"]),
            "saatlik_ucret": float(a["saatlik_ucret"]), "ilk_ucretsiz_dk": int(a["ilk_ucretsiz_dk"]),
            "gunluk_tavan": float(a["gunluk_tavan"]),
        }

    def ayarlari_guncelle(self, yeni: dict) -> dict:
        with self.kilit:
            eski = self.ayarlar()
            try:
                temiz = {
                    "ad": str(yeni.get("ad", eski["ad"])).strip()[:60] or eski["ad"],
                    "kat_sayisi": int(yeni.get("kat_sayisi", eski["kat_sayisi"])),
                    "kat_basi_yer": int(yeni.get("kat_basi_yer", eski["kat_basi_yer"])),
                    "saatlik_ucret": float(yeni.get("saatlik_ucret", eski["saatlik_ucret"])),
                    "ilk_ucretsiz_dk": int(yeni.get("ilk_ucretsiz_dk", eski["ilk_ucretsiz_dk"])),
                    "gunluk_tavan": float(yeni.get("gunluk_tavan", eski["gunluk_tavan"])),
                }
            except (TypeError, ValueError):
                raise IslemHatasi("Ayar değerleri sayı olmalı")
            if not (1 <= temiz["kat_sayisi"] <= 10 and 1 <= temiz["kat_basi_yer"] <= 60):
                raise IslemHatasi("Kat sayısı 1-10, kat başına yer 1-60 arası olmalı")
            if min(temiz["saatlik_ucret"], temiz["ilk_ucretsiz_dk"], temiz["gunluk_tavan"]) < 0:
                raise IslemHatasi("Ücretler negatif olamaz")
            boyut_degisti = (temiz["kat_sayisi"], temiz["kat_basi_yer"]) != (eski["kat_sayisi"], eski["kat_basi_yer"])
            if boyut_degisti and (len(self.kayitlar) or not self.kuyruk.bos_mu()):
                raise IslemHatasi("Kat/yer sayısını değiştirmek için otopark ve sıra boş olmalı")
            self.db.ayar_kaydet(temiz)
            self.yukle()
            return self.ayarlar()

    # ------------------------------------------------------------------ simülasyon
    def simule_et(self, seed: int = 42, saate_kadar: int | None = None) -> dict:
        """Bugünü Ege'nin generator'ıyla simüle eder. Mevcut hareketleri SİLER.

        Olaylar 00:00'dan seçilen saate kadar (en fazla şu ana kadar) işlenir,
        böylece panel 'günün o anındaki' gerçekçi otoparkı gösterir.
        """
        simdi = datetime.now()
        bitis = simdi if saate_kadar is None else min(
            simdi, simdi.replace(hour=min(max(saate_kadar, 0), 23), minute=59, second=0))
        rng = random.Random(seed)
        with self.kilit:
            self.db.hareketleri_sifirla()
            self.yukle()
            giris = cikis = sira = 0
            for olay in gunluk_olaylar(simdi.replace(hour=0, minute=0, second=0, microsecond=0), seed=seed):
                if olay.zaman > bitis:
                    break
                if olay.tip == GIRIS:
                    s = self.giris(olay.plaka, olay.abone, olay.zaman)
                    giris += 1
                    sira += s["durum"] == "sirada"
                elif self.kayitlar.iceride_mi(olay.plaka):
                    on = self.cikis_onizle(olay.plaka, olay.zaman)
                    if olay.abone:
                        self.cikis(olay.plaka, "abonelik", zaman=olay.zaman)
                    elif rng.random() < 0.4:
                        self.cikis(olay.plaka, "nakit", verilen=math.ceil(on["ucret"] / 100) * 100 or 100,
                                   zaman=olay.zaman)
                    else:
                        self.cikis(olay.plaka, "kart", kart_no=str(rng.randint(10**15, 10**16 - 1)),
                                   zaman=olay.zaman)
                    cikis += 1
                elif self.db.kuyruk_bul(olay.plaka):
                    self.siradan_cikar(olay.plaka)  # beklemekten vazgeçti
            return {"giris": giris, "cikis": cikis, "siraya_giren": sira, "bitis": bitis.strftime("%H:%M")}
