# 🅿️ Otonom Otopark Yönetimi

İleri Python dersi proje ödevi. Çok katlı bir otoparkta sensör verisiyle anlık doluluğu takip eden, bariyeri yöneten, kalış süresine göre ücret hesaplayan ve günün yoğun saatlerini tahmin eden bir sistem.

**Ekip:** Burhan Çelik · Ege · Sudenaz Çokyaşar · Muhammet

## Kurulum ve çalıştırma

Python 3.10 veya üstü gerekir.

```bash
git clone https://github.com/BurhanCelik70/autopark-system.git
cd autopark-system
pip install -r requirements.txt

python main.py              # bir günü simüle eder, olayları ve raporu yazdırır
python main.py --sessiz     # sadece gün sonu raporu
python main.py --seed 7 --kat 2 --yer 5   # farklı gün / küçük otopark

python -m pytest            # tüm testler
```

## 🌐 Web sitesi (yönetim paneli)

Otopark sahibinin kullanacağı Flask tabanlı yönetim paneli. Python çekirdeğindeki sınıfların hepsini kullanır, kayıtları SQLite'ta (`otopark.db`) saklar.

```bash
python app.py               # http://127.0.0.1:5000
```

Varsayılan giriş: **admin / otopark123**. Yayında `ADMIN_USER`, `ADMIN_PASS` ve `SECRET_KEY` ortam değişkenleriyle değiştirin.

| Sayfa | Sorumlu | Ne yapar? |
|---|---|---|
| Canlı Panel | Burhan | Kat kat park haritası, doluluk, bekleme sırası, günlük gelir (3 sn'de bir yenilenir) |
| Araç Girişi | Ege | Plaka ile giriş, bariyer animasyonu, otopark doluysa sıraya alma, gün simülasyonu |
| Çıkış & Ödeme | Sudenaz | Süre ve ücret hesabı, nakit (para üstü) / kart / abonelik ile ödeme |
| Ayarlar | Sudenaz | Saatlik ücret, ücretsiz süre, günlük tavan, kat ve yer sayısı |
| Raporlar | Muhammet | Saatlik yoğunluk ve ödeme yöntemi grafikleri, metin raporu indirme |

**Mimari:** `web/servis.py` site ile Python çekirdeği arasındaki köprüdür. Yeni iş mantığı yazılmadı; her işlem ekibin sınıflarından geçer (`Otopark` iterator'ı ile yer bulma, `Kasa.tahsil_et` ile duck typing, `BeklemeKuyrugu` ile sıra...). Aynı anda gelen isteklerde aynı yer iki araca verilmesin diye işlemler kilitle (`threading.RLock`) sıraya konur.

**Yayına alma (Render):** Repoyu Render'a bağlayın, `render.yaml` ayarları otomatik okur. Not: Render'ın ücretsiz planında disk kalıcı değildir; site yeniden başlarsa kayıtlar sıfırlanır. Kalıcı kayıt için PythonAnywhere kullanılabilir.

## Proje yapısı ve görev dağılımı

| Klasör | Sorumlu | İçerik | Ders konusu |
|---|---|---|---|
| `models/` | Burhan | Otopark, Kat, ParkYeri, sensör/doluluk | **Iterator** |
| `simulasyon/` | Ege | Gün boyu araç olayları, plaka kaydı, bariyer | **Generator** |
| `odeme/` | Sudenaz | Tarife, Nakit/Kart/Abonelik, Kasa | **Duck typing**, **Name mangling** |
| `kuyruk_rapor/` | Muhammet | Bekleme sırası, yoğun saat tahmini, rapor | **Linked list** |
| `main.py`, `tests/`, README, sunum | Hepimiz | Birleştirme, test, dokümantasyon | |

## Ders konuları projede nerede?

| Konu | Dosya | Kullanım |
|---|---|---|
| Iterator | `models/otopark.py` | `for yer in otopark:` sadece boş yerleri gezer |
| Generator | `simulasyon/olay_uretici.py` | `gunluk_olaylar()` olayları tek tek `yield` eder |
| Duck typing | `odeme/kasa.py` | `Kasa.tahsil_et()` tipine bakmadan `ode()` çağırır |
| Name mangling | `odeme/kasa.py`, `odeme/odeme_yontemleri.py` | `__toplam`, `__kart_no` dışarıdan erişilemez |
| Linked list | `kuyruk_rapor/bekleme_kuyrugu.py` | Otopark doluyken bekleyen araç sırası |

## Nasıl çalışıyoruz? (ÖNEMLİ)

1. Herkes **sadece kendi klasöründe** çalışır. Başkasının dosyasına dokunmadan önce gruba yazın.
2. **Metot isimlerini ve parametrelerini değiştirmeyin.** `main.py` ve testler bu isimlere güveniyor. Değişmesi gerekiyorsa önce grupta konuşun.
3. `TODO` yazan yerleri doldurun, `raise NotImplementedError` satırını silin.
4. Kendi testinizi geçirin: `python -m pytest tests/test_KLASORUNUZ.py`
5. İsterseniz ekstra test ve özellik ekleyin, puanı artırır.

### Git akışı

```bash
git checkout -b ege-simulasyon          # kendi adınla branch aç
# ... kodla ...
git add .
git commit -m "Generator ile günlük olay üretimi eklendi"
git push -u origin ege-simulasyon
```

Sonra GitHub'da **Pull Request** açın, bir arkadaşınız bakıp `main`'e merge etsin. **`main`'e direkt push yok.**

Commit mesajları ne yapıldığını anlatsın: ✅ `"Ücrete günlük tavan eklendi"` ❌ `"düzeltme"`, `"asdf"`
