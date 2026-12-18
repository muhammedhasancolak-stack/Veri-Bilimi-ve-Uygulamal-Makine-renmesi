// Ev Fiyatı Tahmini — web arayüzü
// Kullanıcı alanları m² girer; API ft² bekler (modelin eğitildiği birim).
const M2_FT2 = 10.7639;
const M_FT = 3.28084;

const ETIKETLER = {
  mahalle: {
    Blmngtn: "Bloomington Heights", Blueste: "Bluestem", BrDale: "Briardale", BrkSide: "Brookside",
    ClearCr: "Clear Creek", CollgCr: "College Creek", Crawfor: "Crawford", Edwards: "Edwards",
    Gilbert: "Gilbert", Greens: "Greens", GrnHill: "Green Hills", IDOTRR: "Iowa DOT ve Demiryolu",
    Landmrk: "Landmark", MeadowV: "Meadow Village", Mitchel: "Mitchell", NAmes: "North Ames",
    NPkVill: "Northpark Villa", NWAmes: "Northwest Ames", NoRidge: "Northridge",
    NridgHt: "Northridge Heights", OldTown: "Old Town", SWISU: "Iowa State Üni. güneybatısı",
    Sawyer: "Sawyer", SawyerW: "Sawyer West", Somerst: "Somerset", StoneBr: "Stone Brook",
    Timber: "Timberland", Veenker: "Veenker",
  },
  ev_stili: {
    "1Story": "1 katlı", "1.5Fin": "1.5 katlı (üst kat bitmiş)", "1.5Unf": "1.5 katlı (üst kat bitmemiş)",
    "2Story": "2 katlı", "2.5Fin": "2.5 katlı (üst kat bitmiş)", "2.5Unf": "2.5 katlı (üst kat bitmemiş)",
    SFoyer: "Ara girişli (split foyer)", SLvl: "Kademeli katlı (split level)",
  },
  bina_tipi: {
    "1Fam": "Müstakil ev", "2fmCon": "İki aileye bölünmüş", Duplex: "Dubleks",
    TwnhsE: "Sıra ev (köşe)", Twnhs: "Sıra ev (ara)",
  },
  imar_bolgesi: {
    RL: "Az yoğun konut", RM: "Orta yoğun konut", RH: "Çok yoğun konut",
    FV: "Planlı yerleşim", "C (all)": "Ticari", "I (all)": "Sanayi", "A (agr)": "Tarım",
  },
};
const VARSAYILAN = { mahalle: "NAmes", ev_stili: "1Story", bina_tipi: "1Fam", imar_bolgesi: "RL" };
const TEK_KATLI = new Set(["1Story", "SFoyer"]);

const $ = (id) => document.getElementById(id);
const form = $("form");
const usd = (v) => v.toLocaleString("tr-TR", { style: "currency", currency: "USD", maximumFractionDigits: 0 });

function listeDoldur(alan, degerler) {
  const sel = $(alan);
  const sirali = [...degerler].sort((a, b) =>
    (ETIKETLER[alan][a] || a).localeCompare(ETIKETLER[alan][b] || b, "tr"));
  sel.innerHTML = sirali
    .map((d) => `<option value="${d}">${ETIKETLER[alan][d] || d}${ETIKETLER[alan][d] ? ` (${d})` : ""}</option>`)
    .join("");
  sel.value = VARSAYILAN[alan];
}

function karsilastirmaDoldur(satirlar, secilen) {
  const govde = document.querySelector("#karsilastirma tbody");
  govde.innerHTML = satirlar.map((r) => {
    const sec = r.model === secilen;
    return `<tr class="${sec ? "secili" : ""}">
      <td>${r.model}${sec ? '<span class="rozet">Yayındaki model</span>' : ""}</td>
      <td>${r.test_r2.toFixed(3)}</td><td>${usd(r.test_rmse)}</td><td>${usd(r.cv_rmse)}</td></tr>`;
  }).join("");
}

function yasamAlaniGuncelle() {
  const toplam = Number(form.birinci_kat_alani.value || 0) + Number(form.ikinci_kat_alani.value || 0);
  $("yasam_alani_goster").textContent = `${toplam} m²`;
}

function evStiliDegisti() {
  // Tek katlı evlerde 2. kat alanı 0 olmalı
  const tek = TEK_KATLI.has(form.ev_stili.value);
  form.ikinci_kat_alani.disabled = tek;
  if (tek) form.ikinci_kat_alani.value = 0;
  yasamAlaniGuncelle();
}

function istekGovdesi() {
  const f = form;
  const n = (ad) => Number(f[ad].value);
  const birinci = n("birinci_kat_alani"), ikinci = n("ikinci_kat_alani");
  return {
    yasam_alani: Math.round((birinci + ikinci) * M2_FT2),
    bodrum_alani: Math.round(n("bodrum_alani") * M2_FT2),
    arsa_alani: Math.round(n("arsa_alani") * M2_FT2),
    cephe_genisligi: Math.round(n("cephe_genisligi") * M_FT),
    birinci_kat_alani: Math.round(birinci * M2_FT2),
    ikinci_kat_alani: Math.round(ikinci * M2_FT2),
    garaj_kapasitesi: n("garaj_kapasitesi"),
    genel_kalite: n("genel_kalite"),
    genel_durum: n("genel_durum"),
    mutfak_kalitesi: f.mutfak_kalitesi.value,
    somine_sayisi: n("somine_sayisi"),
    yapim_yili: n("yapim_yili"),
    yenileme_yili: Math.max(n("yenileme_yili"), n("yapim_yili")),
    toplam_oda: n("toplam_oda"),
    yatak_odasi: n("yatak_odasi"),
    tam_banyo: n("tam_banyo"),
    yarim_banyo: n("yarim_banyo"),
    bodrum_tam_banyo: n("bodrum_tam_banyo"),
    bodrum_yarim_banyo: n("bodrum_yarim_banyo"),
    ev_stili: f.ev_stili.value,
    mahalle: f.mahalle.value,
    imar_bolgesi: f.imar_bolgesi.value,
    bina_tipi: f.bina_tipi.value,
  };
}

function hataGoster(mesaj) {
  const kart = $("sonuc-kart");
  kart.className = "kart hata";
  $("fiyat").textContent = "—";
  $("aralik").textContent = mesaj;
  $("ozet").innerHTML = "";
}

async function tahminEt(olay) {
  olay.preventDefault();
  if (!form.checkValidity()) {
    const ilk = form.querySelector(":invalid");
    hataGoster(`Lütfen "${ilk.closest("label").childNodes[0].textContent.trim()}" alanını kontrol edin.`);
    ilk.focus();
    return;
  }
  const dugme = $("gonder");
  dugme.disabled = true;
  dugme.textContent = "Hesaplanıyor…";
  try {
    const govde = istekGovdesi();
    const yanit = await fetch("/tahmin", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(govde),
    });
    const veri = await yanit.json();
    if (!yanit.ok) {
      const d = veri.detail;
      throw new Error(typeof d === "string" ? d : (d?.[0]?.msg || "Geçersiz giriş"));
    }
    const kart = $("sonuc-kart");
    kart.className = "kart";
    $("fiyat").textContent = usd(veri.tahmini_fiyat);
    $("aralik").textContent = `Olası aralık: ${usd(veri.tahmini_aralik[0])} – ${usd(veri.tahmini_aralik[1])}`;
    const toplamM2 = Number(form.birinci_kat_alani.value) + Number(form.ikinci_kat_alani.value);
    $("ozet").innerHTML = `
      <dt>Yaşam alanı</dt><dd>${toplamM2} m²</dd>
      <dt>m² başına</dt><dd>${usd(veri.tahmini_fiyat / toplamM2)}</dd>
      <dt>Mahalle</dt><dd>${ETIKETLER.mahalle[govde.mahalle] || govde.mahalle}</dd>
      <dt>Ev stili</dt><dd>${ETIKETLER.ev_stili[govde.ev_stili] || govde.ev_stili}</dd>`;
    $("model-adi").textContent = `Model: ${veri.model}`;
    // Mobilde sonuç kartı formun üstünde: sonucu görünür kıl
    if (window.matchMedia("(max-width: 900px)").matches) kart.scrollIntoView({ behavior: "smooth", block: "center" });
  } catch (e) {
    hataGoster(`Tahmin alınamadı: ${e.message}`);
  } finally {
    dugme.disabled = false;
    dugme.textContent = "Fiyatı Tahmin Et";
  }
}

async function baslat() {
  form.genel_kalite.addEventListener("input", (e) => ($("kalite_deger").textContent = e.target.value));
  form.genel_durum.addEventListener("input", (e) => ($("durum_deger").textContent = e.target.value));
  form.birinci_kat_alani.addEventListener("input", yasamAlaniGuncelle);
  form.ikinci_kat_alani.addEventListener("input", yasamAlaniGuncelle);
  form.ev_stili.addEventListener("change", evStiliDegisti);
  form.addEventListener("submit", tahminEt);

  try {
    const bilgi = await (await fetch("/model")).json();
    for (const alan of Object.keys(ETIKETLER)) listeDoldur(alan, bilgi.kategoriler[alan]);
    if (bilgi.karsilastirma) karsilastirmaDoldur(bilgi.karsilastirma, bilgi.model);
    evStiliDegisti();
  } catch {
    hataGoster("Sunucuya ulaşılamadı. Sayfayı yenileyin; sunucu uykudaysa açılması 30–60 sn sürebilir.");
  }
}

baslat();
