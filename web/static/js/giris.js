// Araç girişi, bariyer animasyonu ve simülasyon. Sorumlu: Ege

const kol = document.getElementById("kol");
const bariyerDurum = document.getElementById("bariyer-durum");

function bariyeriAcKapat() {
  kol.classList.add("acik");
  bariyerDurum.textContent = "Açık, araç geçiyor…";
  setTimeout(() => {
    kol.classList.remove("acik");
    bariyerDurum.textContent = "Kapalı";
  }, 2200);
}

document.getElementById("giris-formu").addEventListener("submit", async (e) => {
  e.preventDefault();
  const plaka = document.getElementById("plaka");
  try {
    const s = await api("/api/giris", {
      method: "POST",
      body: { plaka: plaka.value, abone: document.getElementById("abone").checked },
    });
    if (s.durum === "park") {
      bariyeriAcKapat();
      sonucYaz("giris-sonuc", `✓ ${s.plaka} → ${s.kat}. kat, ${s.yer} numaralı yere park edildi`);
    } else {
      sonucYaz("giris-sonuc", `Otopark dolu. ${s.plaka} bekleme sırasına alındı (${s.sira}. sırada)`, true);
    }
    plaka.value = "";
    plaka.focus();
  } catch (err) {
    sonucYaz("giris-sonuc", err.message, true);
  }
});

document.getElementById("simule-formu").addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!confirm("Bugünün tüm kayıtları silinip yeniden simüle edilecek. Devam edilsin mi?")) return;
  try {
    const s = await api("/api/simule", {
      method: "POST",
      body: { seed: document.getElementById("seed").value, saat: document.getElementById("sim-saat").value },
    });
    sonucYaz("simule-sonuc",
      `00:00–${s.bitis} arası simüle edildi: ${s.giris} giriş, ${s.cikis} çıkış, ${s.siraya_giren} araç sıraya girdi. Canlı paneli kontrol edin.`);
  } catch (err) {
    sonucYaz("simule-sonuc", err.message, true);
  }
});
