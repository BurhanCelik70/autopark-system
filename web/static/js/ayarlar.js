// Ayarlar formu. Sorumlu: Sudenaz

const form = document.getElementById("ayar-formu");

function formuDoldur(a) {
  for (const [ad, deger] of Object.entries(a)) {
    if (form.elements[ad]) form.elements[ad].value = deger;
  }
}

api("/api/ayarlar").then(formuDoldur).catch((e) => bildir(e.message, true));

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const veri = Object.fromEntries(new FormData(form));
  try {
    formuDoldur(await api("/api/ayarlar", { method: "POST", body: veri }));
    bildir("Ayarlar kaydedildi");
  } catch (err) {
    bildir(err.message, true);
  }
});
