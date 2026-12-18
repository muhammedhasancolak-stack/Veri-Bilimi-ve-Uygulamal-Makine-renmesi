"""API testleri. Çalıştırma: pytest -q"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient

from src.api import app

istemci = TestClient(app)

ORNEK_EV = {
    "yasam_alani": 1500, "bodrum_alani": 1000, "arsa_alani": 9000, "cephe_genisligi": 70,
    "garaj_kapasitesi": 2, "genel_kalite": 6, "genel_durum": 5, "mutfak_kalitesi": "Gd",
    "somine_sayisi": 1, "yapim_yili": 1995, "toplam_oda": 7, "yatak_odasi": 3,
    "tam_banyo": 2, "yarim_banyo": 1, "ev_stili": "2Story", "birinci_kat_alani": 800,
    "ikinci_kat_alani": 700, "mahalle": "CollgCr",
}


def test_saglik():
    r = istemci.get("/saglik")
    assert r.status_code == 200 and r.json()["durum"] == "çalışıyor"


def test_tahmin_makul_aralikta():
    r = istemci.post("/tahmin", json=ORNEK_EV)
    assert r.status_code == 200, r.text
    fiyat = r.json()["tahmini_fiyat"]
    assert 100_000 < fiyat < 400_000
    alt, ust = r.json()["tahmini_aralik"]
    assert alt < fiyat < ust


def test_daha_kaliteli_ev_daha_pahali():
    ucuz = istemci.post("/tahmin", json={**ORNEK_EV, "genel_kalite": 4}).json()["tahmini_fiyat"]
    pahali = istemci.post("/tahmin", json={**ORNEK_EV, "genel_kalite": 9}).json()["tahmini_fiyat"]
    assert pahali > ucuz


def test_gecersiz_mahalle_reddedilir():
    r = istemci.post("/tahmin", json={**ORNEK_EV, "mahalle": "Kadikoy"})
    assert r.status_code == 422 and "mahalle" in r.json()["detail"]


def test_eksik_zorunlu_alan_reddedilir():
    eksik = {k: v for k, v in ORNEK_EV.items() if k != "yasam_alani"}
    assert istemci.post("/tahmin", json=eksik).status_code == 422


def test_ana_sayfa_html():
    r = istemci.get("/")
    assert r.status_code == 200 and "text/html" in r.headers["content-type"]
    assert "Ev Fiyatı Tahmini" in r.text


def test_statik_dosyalar_ve_grafikler():
    assert istemci.get("/static/app.js").status_code == 200
    assert istemci.get("/static/style.css").status_code == 200
    assert istemci.get("/grafikler/01_fiyat_histogram.png").status_code == 200


def test_model_bilgisi_karsilastirma_icerir():
    veri = istemci.get("/model").json()
    assert len(veri["karsilastirma"]) == 3
    assert veri["model"] in [r["model"] for r in veri["karsilastirma"]]
