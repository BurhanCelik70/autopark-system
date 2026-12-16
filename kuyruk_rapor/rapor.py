"""Gün sonu raporunu metin olarak oluşturur."""


def gunluk_rapor(otopark_adi, toplam_giris, toplam_gelir,
                 yonteme_gore, saatlik, yogun, kuyrukta_bekleyen_max):
    rapor = f"==== {otopark_adi} - Günlük Rapor ====\n"
    rapor += f"Toplam giriş      : {toplam_giris}\n"
    rapor += f"Toplam gelir      : {toplam_gelir:.2f} TL\n"

    for yontem, tutar in yonteme_gore.items():
        rapor += f"  {yontem}: {tutar:.2f} TL\n"

    saatler = []
    for saat in yogun:
        saatler.append(f"{saat:02d}:00")

    if len(saatler) == 0:
        rapor += "En yoğun saatler  : Yok\n"
    else:
        rapor += "En yoğun saatler  : " + ", ".join(saatler) + "\n"

    rapor += f"Maks. bekleyen    : {kuyrukta_bekleyen_max} araç\n"
    rapor += "\nSaatlik giriş (giriş talebi):\n"

    for saat in range(24):
        adet = saatlik.get(saat, 0)
        grafik = "█" * adet
        rapor += f"{saat:02d}:00 {grafik} {adet}\n"
    return rapor
