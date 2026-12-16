// Canlı panel: /api/durum'u 3 saniyede bir çekip haritayı yeniden çizer. Sorumlu: Burhan

function katCiz(kat) {
  const kutu = el("div", "kat");
  const bas = el("div", "kat-basi");
  bas.append(el("span", "", `${kat.no}. Kat`), el("span", "", `%${kat.doluluk} dolu`));
  const yerler = el("div", "yerler");
  for (const y of kat.yerler) {
    const yer = el("div", "yer " + (y.bos ? "bos" : "dolu") + (y.abone ? " abone" : ""));
    yer.append(el("b", "", y.kod.split("-")[1]));
    yer.append(document.createTextNode(y.bos ? "boş" : y.plaka));
    yer.title = y.bos ? `${y.kod} boş` : `${y.kod} · ${y.plaka} · ${sureYaz(y.sure_dk)}${y.abone ? " · abone" : ""}`;
    yerler.append(yer);
  }
  kutu.append(bas, yerler);
  return kutu;
}

function listeDoldur(id, ogeler, bosMesaj, ciz) {
  const liste = document.getElementById(id);
  liste.replaceChildren();
  if (!ogeler.length) { liste.append(el("li", "bos-mesaj", bosMesaj)); return; }
  ogeler.forEach((o) => liste.append(ciz(o)));
}

async function yenile() {
  try {
    const d = await api("/api/durum");
    document.getElementById("otopark-adi").textContent = d.ad;
    document.getElementById("s-doluluk").textContent = `%${d.doluluk}`;
    document.getElementById("s-cubuk").style.width = d.doluluk + "%";
    document.getElementById("s-bos").textContent = d.bos;
    document.getElementById("s-kapasite").textContent = `${d.kapasite} yerden`;
    document.getElementById("s-sira").textContent = d.kuyruk.length;
    document.getElementById("s-gelir").textContent = tl(d.bugun_gelir);
    document.getElementById("s-cikis").textContent = `${d.bugun_cikis} çıkış`;
    document.getElementById("katlar").replaceChildren(...d.katlar.map(katCiz));

    listeDoldur("kuyruk", d.kuyruk, "Sırada araç yok", (p) => {
      const li = el("li");
      const x = el("button", "x-btn", "✕");
      x.title = "Sıradan çıkar";
      x.onclick = async () => {
        try { await api("/api/kuyruk/" + encodeURIComponent(p), { method: "DELETE" }); yenile(); }
        catch (e) { bildir(e.message, true); }
      };
      li.append(el("span", "", p), x);
      return li;
    });
    listeDoldur("son-islemler", d.son_islemler, "Henüz çıkış yok", (i) => {
      const li = el("li");
      li.append(el("span", "", `${i.cikis} · ${i.plaka}`), el("b", "", tl(i.ucret)));
      return li;
    });
    document.getElementById("saat").textContent = new Date().toLocaleTimeString("tr-TR");
  } catch (e) {
    bildir(e.message, true);
  }
}

yenile();
setInterval(yenile, 3000);
