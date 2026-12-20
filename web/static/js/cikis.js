// Çıkış: önce ücret önizleme, sonra seçilen yöntemle ödeme. Sorumlu: Sudenaz

const odemeFormu = document.getElementById("odeme-formu");
const odeBtn = document.getElementById("ode-btn");
let secili = null; // önizlemesi yapılan araç

// Seçilen ödeme yöntemine göre ilgili alanı göster
function alanlariGuncelle() {
  const yontem = odemeFormu.yontem.value;
  document.querySelectorAll("[data-yontem]").forEach((alan) =>
    alan.classList.toggle("gizli", alan.dataset.yontem !== yontem));
}
odemeFormu.addEventListener("change", alanlariGuncelle);

// Kart numarasını 4'lü gruplar halinde yaz
document.getElementById("kart-no").addEventListener("input", (e) => {
  e.target.value = e.target.value.replace(/\D/g, "").slice(0, 16).replace(/(\d{4})(?=\d)/g, "$1 ");
});

document.getElementById("bul-formu").addEventListener("submit", async (e) => {
  e.preventDefault();
  document.getElementById("odeme-sonuc").replaceChildren();
  document.getElementById("odeme-fisi").classList.add("gizli");
  try {
    secili = await api("/api/cikis/onizle", { method: "POST", body: { plaka: document.getElementById("plaka").value } });
    document.getElementById("f-plaka").textContent = secili.plaka + (secili.abone ? " (abone)" : "");
    document.getElementById("f-yer").textContent = secili.yer;
    document.getElementById("f-giris").textContent = secili.giris;
    document.getElementById("f-sure").textContent = sureYaz(secili.sure_dk);
    document.getElementById("f-ucret").textContent = tl(secili.ucret);
    document.getElementById("fis").classList.remove("gizli");
    odemeFormu.yontem.value = secili.abone ? "abonelik" : "nakit";
    document.getElementById("verilen").value = secili.ucret;
    alanlariGuncelle();
    odeBtn.disabled = false;
  } catch (err) {
    secili = null;
    odeBtn.disabled = true;
    document.getElementById("fis").classList.add("gizli");
    sonucYaz("odeme-sonuc", err.message, true);
  }
});

odemeFormu.addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!secili) return;
  try {
    const s = await api("/api/cikis", {
      method: "POST",
      body: {
        plaka: secili.plaka,
        yontem: odemeFormu.yontem.value,
        verilen: document.getElementById("verilen").value,
        kart_no: document.getElementById("kart-no").value,
      },
    });
    let mesaj = `✓ ${s.plaka} çıkış yaptı. ${tl(s.ucret)} tahsil edildi (${s.yontem}).`;
    if (s.para_ustu !== undefined) mesaj += ` Para üstü: ${tl(s.para_ustu)}.`;
    if (s.kart) mesaj += ` Kart: ${s.kart}.`;
    if (s.siradan_giren) mesaj += ` Sıradaki ${s.siradan_giren.plaka} → ${s.siradan_giren.yer} yerine alındı.`;
    sonucYaz("odeme-sonuc", mesaj);
    // Başarılı ödeme sonrası fiş oluştur
document.getElementById("makbuz-plaka").textContent = s.plaka;
document.getElementById("makbuz-yer").textContent = secili.yer;
document.getElementById("makbuz-giris").textContent = secili.giris;
document.getElementById("makbuz-sure").textContent =
  sureYaz(s.sure_dk ?? secili.sure_dk);
document.getElementById("makbuz-yontem").textContent = s.yontem;
document.getElementById("makbuz-ucret").textContent = tl(s.ucret);
document.getElementById("makbuz-para-ustu").textContent =
  s.para_ustu !== undefined ? tl(s.para_ustu) : "-";

document.getElementById("odeme-fisi").classList.remove("gizli");
    secili = null;
    odeBtn.disabled = true;
    document.getElementById("fis").classList.add("gizli");
    document.getElementById("plaka").value = "";
  } catch (err) {
    sonucYaz("odeme-sonuc", err.message, true);
  }
});
// Ödeme fişini yazdır
document.getElementById("fis-yazdir").addEventListener("click", () => {
  window.print();
});
