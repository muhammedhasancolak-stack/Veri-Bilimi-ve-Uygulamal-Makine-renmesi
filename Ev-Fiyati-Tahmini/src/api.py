"""ADIM 5 — Sunum ve API

Ev özelliklerini JSON formatında alıp tahmini satış fiyatını döndüren servis.

Çalıştırma (proje kök klasöründen):
    uvicorn src.api:app --reload
Web sitesi:        http://127.0.0.1:8000/
API dökümantasyonu: http://127.0.0.1:8000/docs
"""
import sys
from pathlib import Path
from typing import Literal

sys.path.insert(0, str(Path(__file__).resolve().parent))

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from ayarlar import EN_IYI_MODEL, KOK, RAPOR_DIR, SEKIL_DIR, TUM_OZELLIKLER
from ozellikler import ozellik_turet

paket = joblib.load(EN_IYI_MODEL)
MODEL = paket["model"]
KATEGORILER = paket["kategoriler"]
WEB_DIR = KOK / "web"


def _karsilastirma_yukle() -> list[dict]:
    """Adım 4'te üretilen model karşılaştırma tablosu (web sayfasında gösterilir)."""
    yol = RAPOR_DIR / "degerlendirme_sonuclari.csv"
    if not yol.exists():
        return []
    df = pd.read_csv(yol)
    return [{"model": r["Model"], "test_r2": r["Test R2"], "test_rmse": r["Test RMSE"],
             "cv_rmse": r["CV RMSE"]} for _, r in df.iterrows()]


KARSILASTIRMA = _karsilastirma_yukle()

app = FastAPI(
    title="Ev Fiyatı Tahmin API",
    description="Konutun yapısal özellikleri, oda sayısı, kat durumu ve konumundan "
                "satış fiyatı (USD) tahmini. Veri: Ames Housing.",
    version="1.1.0",
)
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")
if SEKIL_DIR.exists():
    app.mount("/grafikler", StaticFiles(directory=SEKIL_DIR), name="grafikler")


class EvOzellikleri(BaseModel):
    # Yapısal özellikler
    yasam_alani: float = Field(..., gt=0, description="Zemin üstü yaşam alanı (ft²)", examples=[1500])
    bodrum_alani: float = Field(0, ge=0, description="Bodrum alanı (ft²)", examples=[1000])
    arsa_alani: float = Field(..., gt=0, description="Arsa alanı (ft²)", examples=[9000])
    cephe_genisligi: float = Field(70, gt=0, description="Sokağa cephe genişliği (ft)", examples=[70])
    garaj_kapasitesi: int = Field(0, ge=0, le=5, description="Garajın araç kapasitesi", examples=[2])
    genel_kalite: int = Field(..., ge=1, le=10, description="Genel malzeme/işçilik kalitesi (1-10)", examples=[6])
    genel_durum: int = Field(5, ge=1, le=10, description="Genel durum (1-10)", examples=[5])
    mutfak_kalitesi: Literal["Po", "Fa", "TA", "Gd", "Ex"] = Field(
        "TA", description="Mutfak kalitesi: Po=kötü, Fa=orta-altı, TA=ortalama, Gd=iyi, Ex=mükemmel")
    somine_sayisi: int = Field(0, ge=0, le=5, examples=[1])
    yapim_yili: int = Field(..., ge=1800, le=2030, examples=[1995])
    yenileme_yili: int | None = Field(None, ge=1800, le=2030, description="Boşsa yapım yılı kullanılır")
    satis_yili: int = Field(2010, ge=1800, le=2030, description="Yaş hesabı için referans yıl")
    # Oda sayısı
    toplam_oda: int = Field(..., ge=1, le=20, description="Zemin üstü toplam oda (banyo hariç)", examples=[7])
    yatak_odasi: int = Field(..., ge=0, le=10, examples=[3])
    tam_banyo: int = Field(1, ge=0, le=5, examples=[2])
    yarim_banyo: int = Field(0, ge=0, le=5, examples=[1])
    bodrum_tam_banyo: int = Field(0, ge=0, le=5, examples=[0])
    bodrum_yarim_banyo: int = Field(0, ge=0, le=5, examples=[0])
    # Kat durumu
    ev_stili: str = Field(..., description="1Story, 2Story, 1.5Fin, SLvl, SFoyer ...", examples=["2Story"])
    birinci_kat_alani: float = Field(..., gt=0, description="1. kat alanı (ft²)", examples=[800])
    ikinci_kat_alani: float = Field(0, ge=0, description="2. kat alanı (ft²), yoksa 0", examples=[700])
    # Konum
    mahalle: str = Field(..., description="Mahalle kodu (GET /model ile liste)", examples=["CollgCr"])
    imar_bolgesi: str = Field("RL", description="İmar bölgesi (RL, RM, FV, RH, ...)", examples=["RL"])
    bina_tipi: str = Field("1Fam", description="1Fam, TwnhsE, Duplex, Twnhs, 2fmCon", examples=["1Fam"])


class Tahmin(BaseModel):
    tahmini_fiyat: float
    para_birimi: str = "USD"
    tahmini_aralik: tuple[float, float]
    model: str


def _kategori_kontrol(ev: EvOzellikleri):
    for alan in KATEGORILER:
        deger = getattr(ev, alan)
        if deger not in KATEGORILER[alan]:
            raise HTTPException(422, f"Geçersiz {alan}='{deger}'. Geçerli değerler: {KATEGORILER[alan]}")


@app.get("/", include_in_schema=False)
def ana_sayfa():
    return FileResponse(WEB_DIR / "index.html")


@app.get("/api")
def api_bilgisi():
    return {"mesaj": "Ev Fiyatı Tahmin API", "dokumantasyon": "/docs", "tahmin": "POST /tahmin"}


@app.get("/saglik")
def saglik():
    return {"durum": "çalışıyor", "model": paket["model_adi"]}


@app.get("/model")
def model_bilgisi():
    return {"model": paket["model_adi"], "test_metrikleri": paket["metrikler"],
            "kategoriler": KATEGORILER, "karsilastirma": KARSILASTIRMA}


@app.post("/tahmin", response_model=Tahmin)
def tahmin_et(ev: EvOzellikleri):
    _kategori_kontrol(ev)
    veri = ev.model_dump()
    if veri["yenileme_yili"] is None:
        veri["yenileme_yili"] = veri["yapim_yili"]
    X = ozellik_turet(pd.DataFrame([veri]))[TUM_OZELLIKLER]
    fiyat = float(MODEL.predict(X)[0])
    hata = paket["metrikler"]["Test RMSE"]
    return Tahmin(
        tahmini_fiyat=round(fiyat, -2),
        tahmini_aralik=(round(max(fiyat - hata, 0), -2), round(fiyat + hata, -2)),
        model=paket["model_adi"],
    )
