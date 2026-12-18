// Müşteri sayfası: /api/musait'i 10 saniyede bir çeker. Sorumlu: Burhan

const ETIKET = { musait: "✓ Yer var", az: "⚠ Az yer kaldı", dolu: "✕ Otopark dolu" };

async function yenile() {
  try {
    const d = await fetch("/api/musait").then((r) => r.json());
    document.title = `${d.bos} boş yer · ${d.ad}`;
    document.getElementById("ad").textContent = d.ad;

    const kart = document.getElementById("durum-kart");
    kart.className = "kart durum-kart " + d.durum;
    document.getElementById("durum-etiket").textContent = ETIKET[d.durum];
    document.getElementById("bos").textContent = d.bos;
    document.getElementById("cubuk").style.width = d.doluluk + "%";
    document.getElementById("kapasite").textContent = `${d.kapasite} yerin %${d.doluluk}'i dolu`;

    const sira = document.getElementById("sira-bilgi");
    sira.classList.toggle("gizli", d.bekleyen === 0);
    sira.textContent = `Girişte ${d.bekleyen} araç sırada bekliyor`;

    document.getElementById("katlar").replaceChildren(...d.katlar.map((k) => {
      const satir = el("div", "m-kat" + (k.bos === 0 ? " yok" : ""));
      const cubuk = el("div", "cubuk kalin");
      const dolu = el("i");
      dolu.style.width = Math.round((1 - k.bos / k.kapasite) * 100) + "%";
      cubuk.append(dolu);
      satir.append(el("b", "", `${k.no}. Kat`), cubuk, el("small", "", k.bos ? `${k.bos} boş` : "dolu"));
      return satir;
    }));
    // Kat çubukları genel duruma göre renklensin
    document.getElementById("katlar").className = "m-katlar " + d.durum;

    document.getElementById("t-ucretsiz").textContent = `${d.tarife.ucretsiz_dk} dk`;
    document.getElementById("t-saatlik").textContent = `${d.tarife.saatlik.toLocaleString("tr-TR")} TL`;
    document.getElementById("t-tavan").textContent = `${d.tarife.tavan.toLocaleString("tr-TR")} TL`;
    document.getElementById("guncelleme").textContent = d.guncelleme;
  } catch {
    document.getElementById("durum-etiket").textContent = "Bağlantı hatası, tekrar deneniyor…";
  }
}

yenile();
setInterval(yenile, 10000);
