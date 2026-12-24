"""Özellik türetme: hem veri hazırlamada hem API'de aynı fonksiyon kullanılır."""
import numpy as np
import pandas as pd

from ayarlar import MUTFAK_KALITE_SIRASI


def ozellik_turet(df: pd.DataFrame) -> pd.DataFrame:
    """Ham (Türkçe adlandırılmış) sütunlardan model özelliklerini üretir."""
    df = df.copy()

    # Sıralı kategorik kodlama: mutfak kalitesi Po < Fa < TA < Gd < Ex
    if not pd.api.types.is_numeric_dtype(df["mutfak_kalitesi"]):
        df["mutfak_kalitesi"] = df["mutfak_kalitesi"].map(MUTFAK_KALITE_SIRASI)

    df["toplam_alan"] = df["yasam_alani"] + df["bodrum_alani"]
    df["toplam_banyo"] = (
        df["tam_banyo"] + 0.5 * df["yarim_banyo"]
        + df["bodrum_tam_banyo"] + 0.5 * df["bodrum_yarim_banyo"]
    )
    df["ikinci_kat_var"] = (df["ikinci_kat_alani"] > 0).astype(int)
    # Çok çarpık arsa değişkenleri (çarpıklık ~14 ve ~1.2) log ile dengelenir;
    # polinomsal modelin CV hatasını Ridge ile birlikte biraz daha düşürür.
    df["log_arsa_alani"] = np.log1p(df["arsa_alani"])
    df["log_cephe_genisligi"] = np.log1p(df["cephe_genisligi"])
    df["bina_yasi"] = (df["satis_yili"] - df["yapim_yili"]).clip(lower=0)
    df["yenileme_yasi"] = (df["satis_yili"] - df["yenileme_yili"]).clip(lower=0)
    return df
