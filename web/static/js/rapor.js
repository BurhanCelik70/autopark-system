// Günlük rapor ve grafikler (Chart.js). Sorumlu: Muhammet

const gunInput = document.getElementById("gun");
gunInput.value = new Date().toLocaleDateString("sv-SE"); // YYYY-AA-GG (yerel saat)
let saatlikGrafik, yontemGrafik;

const YONTEM_ADI = { Nakit: "Nakit", KrediKarti: "Kredi kartı", Abonelik: "Abonelik" };

async function yukle() {
  const gun = gunInput.value;
  document.getElementById("indir").href = "/api/rapor/indir?gun=" + gun;
  try {
    const r = await api("/api/rapor?gun=" + gun);
    document.getElementById("r-gelir").textContent = tl(r.toplam_gelir);
    document.getElementById("r-giris").textContent = `${r.toplam_giris} / ${r.toplam_cikis}`;
    document.getElementById("r-sure").textContent = sureYaz(r.ortalama_sure);
    document.getElementById("r-yogun").textContent =
      r.yogun_saatler.length ? r.yogun_saatler.map((s) => String(s).padStart(2, "0") + ":00").join(", ") : "–";
    document.getElementById("r-kuyruk").textContent = `En fazla ${r.max_kuyruk} araç sırada bekledi`;

    const saatler = Array.from({ length: 24 }, (_, i) => i);
    const yogun = new Set(r.yogun_saatler);
    saatlikGrafik?.destroy();
    saatlikGrafik = new Chart(document.getElementById("saatlik-grafik"), {
      type: "bar",
      data: {
        labels: saatler.map((s) => String(s).padStart(2, "0")),
        datasets: [{
          label: "Giriş",
          data: saatler.map((s) => r.saatlik[s] || 0),
          backgroundColor: saatler.map((s) => (yogun.has(s) ? "#d24c4c" : "#2f5d9e")),
          borderRadius: 4,
        }],
      },
      options: { plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } },
    });

    const yontemler = Object.keys(r.yonteme_gore);
    yontemGrafik?.destroy();
    yontemGrafik = new Chart(document.getElementById("yontem-grafik"), {
      type: "doughnut",
      data: {
        labels: yontemler.map((y) => YONTEM_ADI[y] || y),
        datasets: [{ data: yontemler.map((y) => r.yonteme_gore[y]), backgroundColor: ["#2e9d63", "#2f5d9e", "#c48a1a", "#888"] }],
      },
      options: { plugins: { tooltip: { callbacks: { label: (c) => `${c.label}: ${tl(c.raw)}` } } } },
    });
  } catch (e) {
    bildir(e.message, true);
  }
}

gunInput.addEventListener("change", yukle);
yukle();
