"""Proje genelinde kullanılan yollar ve özellik listeleri."""
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
HAM_VERI = KOK / "data" / "raw" / "ames_housing.csv"
TEMIZ_VERI = KOK / "data" / "processed" / "ev_temiz.csv"
MODEL_DIR = KOK / "models"
RAPOR_DIR = KOK / "reports"
SEKIL_DIR = RAPOR_DIR / "figures"
EN_IYI_MODEL = MODEL_DIR / "en_iyi_model.joblib"

RANDOM_STATE = 42
TEST_ORANI = 0.2
CV_KAT = 5

HEDEF = "fiyat"

# Orijinal sütun adı -> Türkçe sütun adı
SUTUN_ESLEME = {
    # Yapısal özellikler
    "Gr Liv Area": "yasam_alani",          # zemin üstü yaşam alanı (ft²)
    "Total Bsmt SF": "bodrum_alani",
    "Lot Area": "arsa_alani",
    "Lot Frontage": "cephe_genisligi",
    "Garage Cars": "garaj_kapasitesi",
    "Garage Area": "garaj_alani",
    "Overall Qual": "genel_kalite",        # 1-10
    "Overall Cond": "genel_durum",         # 1-10
    "Year Built": "yapim_yili",
    "Year Remod/Add": "yenileme_yili",
    "Kitchen Qual": "mutfak_kalitesi",
    "Bldg Type": "bina_tipi",
    "Fireplaces": "somine_sayisi",
    # Oda sayısı
    "TotRms AbvGrd": "toplam_oda",
    "Bedroom AbvGr": "yatak_odasi",
    "Full Bath": "tam_banyo",
    "Half Bath": "yarim_banyo",
    "Bsmt Full Bath": "bodrum_tam_banyo",
    "Bsmt Half Bath": "bodrum_yarim_banyo",
    "Kitchen AbvGr": "mutfak_sayisi",
    # Kat durumu
    "House Style": "ev_stili",             # 1Story, 2Story, 1.5Fin ...
    "1st Flr SF": "birinci_kat_alani",
    "2nd Flr SF": "ikinci_kat_alani",
    # Konum
    "Neighborhood": "mahalle",
    "MS Zoning": "imar_bolgesi",
    # Satış bilgisi (yaş hesabı için)
    "Yr Sold": "satis_yili",
    "Sale Condition": "satis_kosulu",
    # Hedef
    "SalePrice": "fiyat",
}

MUTFAK_KALITE_SIRASI = {"Po": 1, "Fa": 2, "TA": 3, "Gd": 4, "Ex": 5}

# Modelde kullanılan özellikler (API de bunları bekler)
SAYISAL_OZELLIKLER = [
    "yasam_alani", "bodrum_alani", "log_arsa_alani", "log_cephe_genisligi",
    "garaj_kapasitesi", "genel_kalite", "genel_durum", "mutfak_kalitesi",
    "somine_sayisi", "toplam_oda", "yatak_odasi", "toplam_banyo",
    "birinci_kat_alani", "ikinci_kat_alani", "ikinci_kat_var",
    "toplam_alan", "bina_yasi", "yenileme_yasi",
]
KATEGORIK_OZELLIKLER = ["mahalle", "ev_stili", "bina_tipi", "imar_bolgesi"]
TUM_OZELLIKLER = SAYISAL_OZELLIKLER + KATEGORIK_OZELLIKLER
