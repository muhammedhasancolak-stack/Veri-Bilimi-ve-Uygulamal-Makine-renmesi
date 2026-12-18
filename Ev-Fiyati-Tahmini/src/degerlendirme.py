"""ADIM 4 — Değerlendirme ve İyileştirme

- R² ve RMSE değerlerinin karşılaştırılması
- 5-katlı Cross-Validation (eğitim vs CV skoru -> overfitting kontrolü)
- GridSearchCV ile hiperparametre optimizasyonu
- En iyi modelin kaydedilmesi (API bu dosyayı kullanır)

Çalıştırma:  python src/degerlendirme.py
"""
import json

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV, KFold, cross_validate

from ayarlar import (RAPOR_DIR, SEKIL_DIR, MODEL_DIR, EN_IYI_MODEL, CV_KAT, RANDOM_STATE,
                     TEMIZ_VERI, KATEGORIK_OZELLIKLER, SAYISAL_OZELLIKLER)
from modeller import (TEMEL_MODELLER, dogrusal_regresyon, knn_regresyon,
                      polinomsal_regresyon, metrikler, veri_bol)

sns.set_theme(style="whitegrid")
SKORLAR = {"R2": "r2", "RMSE": "neg_root_mean_squared_error"}
KFOLD = KFold(n_splits=CV_KAT, shuffle=True, random_state=RANDOM_STATE)


def cv_degerlendir(model, X, y) -> dict:
    s = cross_validate(model, X, y, cv=KFOLD, scoring=SKORLAR, return_train_score=True, n_jobs=-1)
    return {
        "Eğitim R2": s["train_R2"].mean(),
        "CV R2": s["test_R2"].mean(), "CV R2 std": s["test_R2"].std(),
        "CV RMSE": -s["test_RMSE"].mean(), "CV RMSE std": s["test_RMSE"].std(),
    }


def grid_ara(model, parametreler, X, y) -> GridSearchCV:
    g = GridSearchCV(model, parametreler, cv=KFOLD, scoring=SKORLAR, refit="RMSE", n_jobs=-1)
    return g.fit(X, y)


def main():
    X_egitim, X_test, y_egitim, y_test = veri_bol()

    # ---------- 1) Temel modeller: Cross-Validation ----------
    print("=== 5-katlı Cross-Validation (varsayılan modeller) ===")
    cv_temel = {}
    for ad, kurucu in TEMEL_MODELLER.items():
        cv_temel[ad] = cv_degerlendir(kurucu(), X_egitim, y_egitim)
        r = cv_temel[ad]
        print(f"{ad:34s} Eğitim R2={r['Eğitim R2']:.4f}  CV R2={r['CV R2']:.4f}±{r['CV R2 std']:.4f}  "
              f"CV RMSE={r['CV RMSE']:,.0f}")

    # ---------- 2) Hiperparametre optimizasyonu ----------
    print("\n=== GridSearchCV ===")
    on = "regressor__on_isleme__sayisal__polinom__degree"
    grid_poli = grid_ara(
        polinomsal_regresyon(model=Ridge()),
        {on: [2, 3], "regressor__model__alpha": [1, 10, 30, 100, 300, 1000, 3000]},
        X_egitim, y_egitim)
    print(f"Polinomsal (Ridge) en iyi: {grid_poli.best_params_}  CV RMSE={-grid_poli.best_score_:,.0f}")

    grid_knn = grid_ara(
        knn_regresyon(),
        {"regressor__model__n_neighbors": list(range(2, 31)),
         "regressor__model__weights": ["uniform", "distance"],
         "regressor__model__p": [1, 2]},
        X_egitim, y_egitim)
    print(f"KNN en iyi: {grid_knn.best_params_}  CV RMSE={-grid_knn.best_score_:,.0f}")

    poli_p = grid_poli.best_params_
    knn_p = grid_knn.best_params_
    iyilestirilmis = {
        "Doğrusal Regresyon": dogrusal_regresyon(),   # hiperparametresi yok
        f"Polinomsal + Ridge (derece={poli_p[on]}, α={poli_p['regressor__model__alpha']})":
            grid_poli.best_estimator_,
        f"KNN (k={knn_p['regressor__model__n_neighbors']}, {knn_p['regressor__model__weights']}, "
        f"p={knn_p['regressor__model__p']})": grid_knn.best_estimator_,
    }

    # ---------- 3) İyileştirilmiş modeller: CV + test ----------
    print("\n=== İyileştirilmiş modeller: CV ve test ===")
    satirlar = []
    for (temel_ad, _), (ad, model) in zip(TEMEL_MODELLER.items(), iyilestirilmis.items()):
        cv = cv_degerlendir(model, X_egitim, y_egitim)
        model.fit(X_egitim, y_egitim)
        test = metrikler(y_test, model.predict(X_test))
        satirlar.append({"Model": ad, "Temel model": temel_ad, **cv,
                         "Test R2": test["R2"], "Test RMSE": test["RMSE"], "Test MAE": test["MAE"],
                         "_model": model})
        print(f"{ad:45s} CV RMSE={cv['CV RMSE']:,.0f}  Test R2={test['R2']:.4f}  Test RMSE={test['RMSE']:,.0f}")

    # Seçim test kümesine değil CV RMSE'ye göre yapılır (veri sızıntısını önlemek için)
    en_iyi = min(satirlar, key=lambda r: r["CV RMSE"])
    print(f"\nEn iyi model (CV RMSE'ye göre): {en_iyi['Model']}")

    # Temel modellerin test sonuçları (Adım 3) karşılaştırma için
    temel_test = {}
    for ad, kurucu in TEMEL_MODELLER.items():
        m = kurucu().fit(X_egitim, y_egitim)
        temel_test[ad] = metrikler(y_test, m.predict(X_test))

    # ---------- 4) Grafikler ----------
    # 4a) Önce / sonra karşılaştırma
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    etiketler = ["Doğrusal", "Polinomsal", "KNN"]
    x = np.arange(3); w = 0.38
    once = [temel_test[r["Temel model"]] for r in satirlar]
    for i, (metrik, baslik) in enumerate([("R2", "Test R² (yüksek daha iyi)"), ("RMSE", "Test RMSE, USD (düşük daha iyi)")]):
        a = [o[metrik] for o in once]; b = [r[f"Test {metrik}"] for r in satirlar]
        b1 = ax[i].bar(x - w / 2, a, w, label="Varsayılan (Adım 3)", color="#a9c6de")
        b2 = ax[i].bar(x + w / 2, b, w, label="İyileştirilmiş (Adım 4)", color="#2a6f97")
        bicim = "{:.3f}" if metrik == "R2" else "{:,.0f}"
        ax[i].bar_label(b1, labels=[bicim.format(v) for v in a], fontsize=8)
        ax[i].bar_label(b2, labels=[bicim.format(v) for v in b], fontsize=8)
        ax[i].set(xticks=x, xticklabels=etiketler, title=baslik)
        if metrik == "R2":
            ax[i].set_ylim(0.85, 0.95)
    ax[0].legend(loc="lower left")
    fig.tight_layout(); fig.savefig(SEKIL_DIR / "08_model_karsilastirma.png", dpi=120); plt.close(fig)

    # 4b) Gerçek vs tahmin ve artıklar (en iyi model)
    tahmin = en_iyi["_model"].predict(X_test)
    artik = y_test - tahmin
    fig, ax = plt.subplots(1, 2, figsize=(13, 5))
    ax[0].scatter(y_test, tahmin, s=10, alpha=.5, color="#2a6f97")
    sinir = [min(y_test.min(), tahmin.min()), max(y_test.max(), tahmin.max())]
    ax[0].plot(sinir, sinir, "--", color="#c1121f", label="Mükemmel tahmin")
    ax[0].set(title=f"Gerçek vs Tahmin — {en_iyi['Model']}\nTest R²={en_iyi['Test R2']:.3f}, RMSE={en_iyi['Test RMSE']:,.0f} USD",
              xlabel="Gerçek fiyat (USD)", ylabel="Tahmin (USD)")
    ax[0].legend()
    ax[1].scatter(tahmin, artik, s=10, alpha=.5, color="#2a6f97")
    ax[1].axhline(0, color="#c1121f", ls="--")
    ax[1].set(title="Artıklar (Gerçek − Tahmin)", xlabel="Tahmin (USD)", ylabel="Artık (USD)")
    fig.tight_layout(); fig.savefig(SEKIL_DIR / "09_gercek_vs_tahmin.png", dpi=120); plt.close(fig)

    # 4c) Hiperparametre eğrileri
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.5))
    kr = pd.DataFrame(grid_knn.cv_results_)
    for (wt, p), g in kr.groupby(["param_regressor__model__weights", "param_regressor__model__p"]):
        ax[0].plot(g["param_regressor__model__n_neighbors"], -g["mean_test_RMSE"], marker=".", label=f"{wt}, p={p}")
    ax[0].set(title="KNN: k değerine göre CV RMSE", xlabel="k (komşu sayısı)", ylabel="CV RMSE (USD)")
    ax[0].legend(fontsize=8)
    pr = pd.DataFrame(grid_poli.cv_results_)
    for d, g in pr.groupby(f"param_{on}"):
        ax[1].plot(g["param_regressor__model__alpha"], -g["mean_test_RMSE"], marker="o", label=f"derece={d}")
    ax[1].set(xscale="log", yscale="log", title="Polinomsal + Ridge: α ve dereceye göre CV RMSE (log ölçek)",
              xlabel="α (Ridge düzenlileştirme)", ylabel="CV RMSE (USD)")
    ax[1].legend()
    fig.tight_layout(); fig.savefig(SEKIL_DIR / "10_hiperparametre.png", dpi=120); plt.close(fig)

    # ---------- 5) En iyi modeli kaydet (tüm veriyle yeniden eğitilmez; test skoru dürüst kalsın) ----------
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(TEMIZ_VERI)
    paket = {
        "model": en_iyi["_model"],
        "model_adi": en_iyi["Model"],
        "metrikler": {"Test R2": en_iyi["Test R2"], "Test RMSE": en_iyi["Test RMSE"],
                      "Test MAE": en_iyi["Test MAE"], "CV RMSE": en_iyi["CV RMSE"]},
        "sayisal_ozellikler": SAYISAL_OZELLIKLER,
        "kategoriler": {k: sorted(df[k].unique().tolist()) for k in KATEGORIK_OZELLIKLER},
    }
    joblib.dump(paket, EN_IYI_MODEL)
    print(f"Model kaydedildi -> {EN_IYI_MODEL.relative_to(EN_IYI_MODEL.parents[1])}")

    # ---------- 6) Rapor ----------
    tablo = pd.DataFrame([{k: v for k, v in r.items() if k != "_model"} for r in satirlar])
    tablo.to_csv(RAPOR_DIR / "degerlendirme_sonuclari.csv", index=False)
    with open(RAPOR_DIR / "metrikler.json", "w", encoding="utf-8") as f:
        json.dump({"en_iyi_model": en_iyi["Model"], **paket["metrikler"]}, f, ensure_ascii=False, indent=2)

    with open(RAPOR_DIR / "degerlendirme.md", "w", encoding="utf-8") as f:
        f.write("# Adım 4 — Değerlendirme ve İyileştirme\n\n")
        f.write(f"## 1. Varsayılan modeller: {CV_KAT}-katlı Cross-Validation (eğitim kümesi)\n\n")
        f.write("Eğitim R² ile CV R² arasındaki fark büyükse model ezberliyor (overfitting).\n\n")
        f.write("| Model | Eğitim R² | CV R² | Fark | CV RMSE (USD) |\n|---|---|---|---|---|\n")
        for ad, r in cv_temel.items():
            f.write(f"| {ad} | {r['Eğitim R2']:.4f} | {r['CV R2']:.4f} ± {r['CV R2 std']:.4f} | "
                    f"{r['Eğitim R2'] - r['CV R2']:.4f} | {r['CV RMSE']:,.0f} ± {r['CV RMSE std']:,.0f} |\n")
        f.write("\n## 2. Hiperparametre optimizasyonu (GridSearchCV)\n\n")
        f.write(f"- **Polinomsal + Ridge:** derece ∈ {{2,3}}, α ∈ {{1,10,30,100,300,1000,3000}} → "
                f"en iyi derece={poli_p[on]}, α={poli_p['regressor__model__alpha']} "
                f"(CV RMSE {-grid_poli.best_score_:,.0f})\n")
        f.write(f"- **KNN:** k ∈ [2, 30], ağırlık ∈ {{uniform, distance}}, p ∈ {{1 (Manhattan), 2 (Öklid)}} → "
                f"en iyi k={knn_p['regressor__model__n_neighbors']}, {knn_p['regressor__model__weights']}, "
                f"p={knn_p['regressor__model__p']} (CV RMSE {-grid_knn.best_score_:,.0f})\n\n")
        f.write("## 3. Test kümesi: varsayılan ve iyileştirilmiş modeller\n\n")
        f.write("| Model | Test R² (önce → sonra) | Test RMSE USD (önce → sonra) | Test MAE | CV RMSE |\n|---|---|---|---|---|\n")
        for r, o in zip(satirlar, once):
            f.write(f"| {r['Model']} | {o['R2']:.4f} → **{r['Test R2']:.4f}** | {o['RMSE']:,.0f} → **{r['Test RMSE']:,.0f}** | "
                    f"{r['Test MAE']:,.0f} | {r['CV RMSE']:,.0f} |\n")
        f.write(f"\n**Seçilen model:** {en_iyi['Model']}. Model, test kümesine bakılmadan en düşük CV RMSE'ye göre seçildi. "
                f"Test R² = **{en_iyi['Test R2']:.4f}**, RMSE = **{en_iyi['Test RMSE']:,.0f} USD**, "
                f"MAE = **{en_iyi['Test MAE']:,.0f} USD**.\n\n")
        for ad in ["08_model_karsilastirma.png", "09_gercek_vs_tahmin.png", "10_hiperparametre.png"]:
            f.write(f"![{ad}](figures/{ad})\n\n")


if __name__ == "__main__":
    main()
