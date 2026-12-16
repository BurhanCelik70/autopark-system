// Bütün sayfaların kullandığı yardımcı fonksiyonlar. Sorumlu: Burhan

// API'ye istek atar; hata gelirse mesajı ile Error fırlatır
async function api(yol, secenek = {}) {
  const ayar = { headers: { "Content-Type": "application/json" }, ...secenek };
  if (ayar.body && typeof ayar.body !== "string") ayar.body = JSON.stringify(ayar.body);
  const cevap = await fetch(yol, ayar);
  if (cevap.status === 401) { location.href = "/giris"; return; }
  const veri = await cevap.json();
  if (!cevap.ok) throw new Error(veri.hata || "Bir hata oluştu");
  return veri;
}

function tl(sayi) {
  return Number(sayi).toLocaleString("tr-TR", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " TL";
}

function sureYaz(dk) {
  const s = Math.floor(dk / 60), d = dk % 60;
  return s ? `${s} sa ${d} dk` : `${d} dk`;
}

let bildirimZamani;
function bildir(mesaj, hata = false) {
  const kutu = document.getElementById("bildirim");
  kutu.textContent = mesaj;
  kutu.className = "bildirim goster" + (hata ? " hata" : "");
  clearTimeout(bildirimZamani);
  bildirimZamani = setTimeout(() => (kutu.className = "bildirim"), 3500);
}

// Sonuç kutusuna güvenli şekilde (textContent ile) mesaj yazar
function sonucYaz(id, mesaj, hata = false) {
  const kutu = document.getElementById(id);
  kutu.replaceChildren();
  const div = document.createElement("div");
  div.className = hata ? "hata" : "tamam";
  div.textContent = mesaj;
  kutu.appendChild(div);
}

function el(etiket, sinif, metin) {
  const e = document.createElement(etiket);
  if (sinif) e.className = sinif;
  if (metin !== undefined) e.textContent = metin;
  return e;
}
