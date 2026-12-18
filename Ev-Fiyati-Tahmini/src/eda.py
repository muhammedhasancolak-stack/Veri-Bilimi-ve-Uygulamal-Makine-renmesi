"""ADIM 2 — İstatistik ve Keşifsel Veri Analizi (EDA)

- Fiyatı en çok etkileyen değişkenlerin korelasyon analizi
- Fiyat dağılımı için histogram, ilişkiler için scatter grafikleri

Çalıştırma:  python src/eda.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from ayarlar import TEMIZ_VERI, SEKIL_DIR, RAPOR_DIR, HEDEF, SAYISAL_OZELLIKLER

sns.set_theme(style="whitegrid")
ANA_RENK = "#2a6f97"


def kaydet(fig, ad):
    fig.tight_layout()
    fig.savefig(SEKIL_DIR / ad, dpi=120)
    plt.close(fig)


def main():
    SEKIL_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(TEMIZ_VERI)
    fiyat = df[HEDEF]

    # --- Betimsel istatistikler ---
    istat = {
        "Gözlem sayısı": len(fiyat),
        "Ortalama": fiyat.mean(),
        "Medyan": fiyat.median(),
        "Standart sapma": fiyat.std(),
        "Minimum": fiyat.min(),
        "Maksimum": fiyat.max(),
        "Çarpıklık (ham)": fiyat.skew(),
        "Çarpıklık (log)": np.log1p(fiyat).skew(),
        "Basıklık (ham)": fiyat.kurt(),
    }

    # --- Korelasyon ---
    korelasyon = df[SAYISAL_OZELLIKLER + [HEDEF]].corr()[HEDEF].drop(HEDEF)
    korelasyon = korelasyon.sort_values(key=abs, ascending=False)

    # 1) Fiyat dağılımı histogramı (ham ve log)
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
    sns.histplot(fiyat, bins=50, kde=True, color=ANA_RENK, ax=ax[0])
    ax[0].axvline(fiyat.mean(), color="#c1121f", ls="--", label=f"Ortalama {fiyat.mean():,.0f}")
    ax[0].axvline(fiyat.median(), color="#333", ls=":", label=f"Medyan {fiyat.median():,.0f}")
    ax[0].set(title=f"Satış Fiyatı Dağılımı (çarpıklık={fiyat.skew():.2f})", xlabel="Fiyat (USD)", ylabel="Ev sayısı")
    ax[0].legend()
    sns.histplot(np.log1p(fiyat), bins=50, kde=True, color=ANA_RENK, ax=ax[1])
    ax[1].set(title=f"log(1+Fiyat) Dağılımı (çarpıklık={np.log1p(fiyat).skew():.2f})", xlabel="log(1+Fiyat)", ylabel="Ev sayısı")
    kaydet(fig, "01_fiyat_histogram.png")

    # 2) Korelasyon bar grafiği
    fig, ax = plt.subplots(figsize=(8, 6))
    renkler = [ANA_RENK if v > 0 else "#c1121f" for v in korelasyon.values]
    ax.barh(korelasyon.index[::-1], korelasyon.values[::-1], color=renkler[::-1])
    ax.set(title="Özelliklerin Fiyatla Korelasyonu (Pearson)", xlabel="Korelasyon katsayısı")
    for i, v in enumerate(korelasyon.values[::-1]):
        ax.text(v + (0.01 if v > 0 else -0.01), i, f"{v:.2f}", va="center",
                ha="left" if v > 0 else "right", fontsize=8)
    kaydet(fig, "02_korelasyon_bar.png")

    # 3) Korelasyon ısı haritası (en güçlü 10 + fiyat)
    ilk10 = list(korelasyon.index[:10]) + [HEDEF]
    fig, ax = plt.subplots(figsize=(9, 7.5))
    sns.heatmap(df[ilk10].corr(), annot=True, fmt=".2f", cmap="RdBu_r", center=0,
                vmin=-1, vmax=1, square=True, cbar_kws={"shrink": .8}, ax=ax)
    ax.set_title("Fiyatla En İlişkili 10 Özelliğin Korelasyon Matrisi")
    kaydet(fig, "03_korelasyon_isi_haritasi.png")

    # 4) Scatter grafikleri: en güçlü sürekli değişkenler
    scatter_ozellikler = ["yasam_alani", "toplam_alan", "bodrum_alani", "bina_yasi"]
    fig, axes = plt.subplots(2, 2, figsize=(12, 9))
    for ax, oz in zip(axes.ravel(), scatter_ozellikler):
        sns.regplot(data=df, x=oz, y=HEDEF, ax=ax, scatter_kws={"s": 8, "alpha": .35, "color": ANA_RENK},
                    line_kws={"color": "#c1121f"})
        ax.set(title=f"{oz} vs fiyat (r={korelasyon[oz]:.2f})", ylabel="Fiyat (USD)")
    kaydet(fig, "04_scatter_grafikleri.png")

    # 5) Genel kalite ve oda sayısı -> fiyat (kutu grafikleri)
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.5))
    sns.boxplot(data=df, x="genel_kalite", y=HEDEF, color=ANA_RENK, ax=ax[0], fliersize=2)
    ax[0].set(title="Genel Kaliteye Göre Fiyat", xlabel="Genel kalite (1-10)", ylabel="Fiyat (USD)")
    sns.boxplot(data=df, x="toplam_oda", y=HEDEF, color=ANA_RENK, ax=ax[1], fliersize=2)
    ax[1].set(title="Toplam Oda Sayısına Göre Fiyat", xlabel="Zemin üstü oda sayısı", ylabel="Fiyat (USD)")
    kaydet(fig, "05_kalite_oda_kutu.png")

    # 6) Kat durumu (ev stili)
    sira = df.groupby("ev_stili")[HEDEF].median().sort_values().index
    fig, ax = plt.subplots(figsize=(10, 4.5))
    sns.boxplot(data=df, x="ev_stili", y=HEDEF, order=sira, color=ANA_RENK, ax=ax, fliersize=2)
    ax.set(title="Kat Durumuna (Ev Stili) Göre Fiyat", xlabel="Ev stili", ylabel="Fiyat (USD)")
    kaydet(fig, "06_kat_durumu_kutu.png")

    # 7) Konum (mahalle)
    mahalle_med = df.groupby("mahalle")[HEDEF].median().sort_values()
    fig, ax = plt.subplots(figsize=(13, 5))
    sns.boxplot(data=df, x="mahalle", y=HEDEF, order=mahalle_med.index, color=ANA_RENK, ax=ax, fliersize=2)
    ax.set(title="Mahalleye Göre Fiyat (medyana göre sıralı)", xlabel="Mahalle", ylabel="Fiyat (USD)")
    ax.tick_params(axis="x", rotation=60)
    kaydet(fig, "07_mahalle_kutu.png")

    # --- Özet rapor ---
    with open(RAPOR_DIR / "eda_ozet.md", "w", encoding="utf-8") as f:
        f.write("# Adım 2 — İstatistik ve EDA Özeti\n\n## Fiyat (SalePrice) betimsel istatistikleri\n\n")
        f.write("| İstatistik | Değer |\n|---|---|\n")
        for k, v in istat.items():
            f.write(f"| {k} | {v:,.2f} |\n" if isinstance(v, float) else f"| {k} | {v} |\n")
        f.write("\nFiyat dağılımı sağa çarpıktır; log dönüşümü dağılımı normale yaklaştırır. "
                "Bu nedenle modeller `log1p(fiyat)` üzerinde eğitilir.\n\n")
        f.write("## Fiyatla korelasyon (en güçlüden zayıfa)\n\n| Özellik | r |\n|---|---|\n")
        for k, v in korelasyon.items():
            f.write(f"| {k} | {v:.3f} |\n")
        f.write("\n## Mahalleye göre medyan fiyat\n\n")
        f.write(f"- En pahalı 3: {', '.join(f'{m} ({v:,.0f})' for m, v in mahalle_med[::-1][:3].items())}\n")
        f.write(f"- En ucuz 3: {', '.join(f'{m} ({v:,.0f})' for m, v in mahalle_med[:3].items())}\n\n")
        f.write("## Grafikler\n\n")
        for p in sorted(SEKIL_DIR.glob("0*.png")):
            f.write(f"![{p.stem}](figures/{p.name})\n\n")

    print("İstatistikler:"); [print(f"  {k}: {v:,.2f}" if isinstance(v, float) else f"  {k}: {v}") for k, v in istat.items()]
    print("\nFiyatla en güçlü 8 korelasyon:\n", korelasyon.head(8).round(3).to_string())
    print(f"\nGrafikler -> {SEKIL_DIR}")


if __name__ == "__main__":
    main()
