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
