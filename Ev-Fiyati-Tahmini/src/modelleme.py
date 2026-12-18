"""ADIM 3 — Modelleme

Doğrusal Regresyon, Polinomsal Regresyon ve KNN Regresyon modellerinin
varsayılan ayarlarla eğitilmesi ve test kümesinde ilk karşılaştırma.

Çalıştırma:  python src/modelleme.py
"""
import pandas as pd

from ayarlar import RAPOR_DIR
from modeller import TEMEL_MODELLER, metrikler, veri_bol


def main():
    X_egitim, X_test, y_egitim, y_test = veri_bol()
    print(f"Eğitim: {len(X_egitim)} ev | Test: {len(X_test)} ev\n")

    satirlar = []
    for ad, kurucu in TEMEL_MODELLER.items():
        model = kurucu().fit(X_egitim, y_egitim)
        egitim = metrikler(y_egitim, model.predict(X_egitim))
        test = metrikler(y_test, model.predict(X_test))
        satirlar.append({
            "Model": ad,
            "Eğitim R2": egitim["R2"], "Test R2": test["R2"],
            "Eğitim RMSE": egitim["RMSE"], "Test RMSE": test["RMSE"],
            "Test MAE": test["MAE"],
        })
        print(f"{ad:34s} Test R2={test['R2']:.4f}  RMSE={test['RMSE']:,.0f} USD")

    sonuc = pd.DataFrame(satirlar)
    sonuc.to_csv(RAPOR_DIR / "model_sonuclari.csv", index=False)

    with open(RAPOR_DIR / "modelleme.md", "w", encoding="utf-8") as f:
        f.write("# Adım 3 — Modelleme (varsayılan ayarlar)\n\n")
        f.write(f"Eğitim kümesi: {len(X_egitim)} ev, test kümesi: {len(X_test)} ev (%80/%20, random_state=42). "
                "Hedef log1p(fiyat) üzerinde eğitildi; metrikler USD ölçeğinde.\n\n")
        f.write("| Model | Eğitim R² | Test R² | Eğitim RMSE | Test RMSE | Test MAE |\n|---|---|---|---|---|---|\n")
        for r in satirlar:
            f.write(f"| {r['Model']} | {r['Eğitim R2']:.4f} | {r['Test R2']:.4f} | "
                    f"{r['Eğitim RMSE']:,.0f} | {r['Test RMSE']:,.0f} | {r['Test MAE']:,.0f} |\n")


if __name__ == "__main__":
    main()
