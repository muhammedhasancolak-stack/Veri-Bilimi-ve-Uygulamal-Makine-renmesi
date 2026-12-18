"""ADIM 1 — Veri Hazırlama

- Eksik yapısal özelliklerin doldurulması
- Aykırı lüks / hatalı ilan fiyatlarının ayıklanması
- Kategorik kodlama (sıralı kodlama burada, One-Hot modelleme pipeline'ında)

Çalıştırma:  python src/veri_hazirlama.py
"""
import numpy as np
import pandas as pd

from ayarlar import (HAM_VERI, TEMIZ_VERI, SUTUN_ESLEME, TUM_OZELLIKLER,
                     HEDEF, RAPOR_DIR)
from ozellikler import ozellik_turet


def yukle() -> pd.DataFrame:
    df = pd.read_csv(HAM_VERI)
    df = df[list(SUTUN_ESLEME)].rename(columns=SUTUN_ESLEME)
    return df


def eksikleri_doldur(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # Bodrum/garaj yoksa alan ve sayılar 0'dır (NA = "yok")
    for s in ["bodrum_alani", "garaj_kapasitesi", "garaj_alani",
              "bodrum_tam_banyo", "bodrum_yarim_banyo"]:
        df[s] = df[s].fillna(0)

    # Cephe genişliği: aynı mahalledeki evlerin medyanı
    df["cephe_genisligi"] = df.groupby("mahalle")["cephe_genisligi"].transform(
        lambda s: s.fillna(s.median()))
    df["cephe_genisligi"] = df["cephe_genisligi"].fillna(df["cephe_genisligi"].median())

    # Kalan sayısal -> medyan, kategorik -> mod
    for s in df.columns:
        if df[s].isna().any():
            if not pd.api.types.is_numeric_dtype(df[s]):
                df[s] = df[s].fillna(df[s].mode()[0])
            else:
                df[s] = df[s].fillna(df[s].median())
    return df


def aykirilari_ayikla(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    rapor = {}
    # 1) Çok büyük evler: 3'ü kısmi satış (hatalı fiyat), 2'si aşırı lüks.
    #    Veri setinin yazarı (De Cock) da 4000 ft² üstünü çıkarmayı önerir.
    maske_buyuk = df["yasam_alani"] > 4000
    rapor["yasam_alani > 4000 ft²"] = int(maske_buyuk.sum())

    # 2) log(fiyat) üzerinde 3×IQR dışı: aşırı düşük/yüksek (hatalı) ilanlar
    log_fiyat = np.log(df[HEDEF])
    q1, q3 = log_fiyat.quantile([0.25, 0.75])
    iqr = q3 - q1
    maske_fiyat = (log_fiyat < q1 - 3 * iqr) | (log_fiyat > q3 + 3 * iqr)
    rapor["log(fiyat) 3×IQR dışı"] = int((maske_fiyat & ~maske_buyuk).sum())

    temiz = df[~(maske_buyuk | maske_fiyat)].reset_index(drop=True)
    return temiz, rapor


def main():
    df = yukle()
    ham_satir = len(df)
    print(f"Ham veri: {df.shape}")
    eksik_once = df.isna().sum()
    eksik_once = eksik_once[eksik_once > 0].sort_values(ascending=False)
    print("\nEksik değerler (doldurma öncesi):\n", eksik_once.to_string())

    df = eksikleri_doldur(df)
    assert df.isna().sum().sum() == 0

    df, aykiri_rapor = aykirilari_ayikla(df)
    print("\nÇıkarılan aykırı kayıtlar:", aykiri_rapor)

    df = ozellik_turet(df)
    df = df[TUM_OZELLIKLER + [HEDEF]]
    TEMIZ_VERI.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(TEMIZ_VERI, index=False)
    print(f"\nTemiz veri: {df.shape} -> {TEMIZ_VERI.relative_to(TEMIZ_VERI.parents[2])}")

    RAPOR_DIR.mkdir(parents=True, exist_ok=True)
    with open(RAPOR_DIR / "veri_hazirlama.md", "w", encoding="utf-8") as f:
        f.write("# Adım 1 — Veri Hazırlama Özeti\n\n")
        f.write(f"- Ham veri: **{ham_satir}** satır; seçilen sütun sayısı: **{len(SUTUN_ESLEME)}**\n")
        f.write(f"- Temiz veri: **{df.shape[0]}** satır, **{len(TUM_OZELLIKLER)}** özellik + hedef\n\n")
        f.write("## Doldurulan eksik değerler\n\n| Sütun | Eksik sayısı | Yöntem |\n|---|---|---|\n")
        yontem = {"cephe_genisligi": "Mahalle medyanı"}
        for s, n in eksik_once.items():
            y = yontem.get(s, "0 (yapı yok)" if s.startswith(("bodrum", "garaj")) else "Medyan / mod")
            f.write(f"| {s} | {n} | {y} |\n")
        f.write("\n## Çıkarılan aykırı kayıtlar\n\n")
        for k, v in aykiri_rapor.items():
            f.write(f"- {k}: **{v}** kayıt\n")
        f.write("\n## Türetilen özellikler\n\n"
                "- `toplam_alan` = yaşam alanı + bodrum alanı\n"
                "- `toplam_banyo` = tam + 0.5·yarım (bodrum dahil)\n"
                "- `ikinci_kat_var` = ikinci kat alanı > 0\n"
                "- `bina_yasi` = satış yılı − yapım yılı\n"
                "- `yenileme_yasi` = satış yılı − yenileme yılı\n"
                "- `log_arsa_alani`, `log_cephe_genisligi` = log(1+x); arsa alanı çok çarpık (çarpıklık ≈ 14)\n"
                "- `mutfak_kalitesi` sıralı kodlandı (Po=1 … Ex=5)\n")


if __name__ == "__main__":
    main()
