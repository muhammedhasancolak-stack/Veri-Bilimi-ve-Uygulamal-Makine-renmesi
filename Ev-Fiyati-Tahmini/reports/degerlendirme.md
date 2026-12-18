# Adım 4 — Değerlendirme ve İyileştirme

## 1. Varsayılan modeller: 5-katlı Cross-Validation (eğitim kümesi)

Eğitim R² ile CV R² arasındaki fark büyükse model ezberliyor (overfitting).

| Model | Eğitim R² | CV R² | Fark | CV RMSE (USD) |
|---|---|---|---|---|
| Doğrusal Regresyon | 0.9313 | 0.9243 ± 0.0108 | 0.0070 | 21,461 ± 1,314 |
| Polinomsal Regresyon (derece=2) | 0.9474 | -282.8388 ± 567.4089 | 283.7862 | 633,461 ± 1,210,182 |
| KNN Regresyon (k=5) | 0.9308 | 0.8942 ± 0.0099 | 0.0366 | 25,419 ± 1,275 |

## 2. Hiperparametre optimizasyonu (GridSearchCV)

- **Polinomsal + Ridge:** derece ∈ {2,3}, α ∈ {1,10,30,100,300,1000,3000} → en iyi derece=2, α=30 (CV RMSE 21,794)
- **KNN:** k ∈ [2, 30], ağırlık ∈ {uniform, distance}, p ∈ {1 (Manhattan), 2 (Öklid)} → en iyi k=10, distance, p=1 (CV RMSE 24,564)

## 3. Test kümesi: varsayılan ve iyileştirilmiş modeller

| Model | Test R² (önce → sonra) | Test RMSE USD (önce → sonra) | Test MAE | CV RMSE |
|---|---|---|---|---|
| Doğrusal Regresyon | 0.9277 → **0.9277** | 21,070 → **21,070** | 13,508 | 21,461 |
| Polinomsal + Ridge (derece=2, α=30) | 0.9189 → **0.9308** | 22,305 → **20,603** | 13,330 | 21,794 |
| KNN (k=10, distance, p=1) | 0.8997 → **0.9112** | 24,808 → **23,346** | 14,364 | 24,564 |

**Seçilen model:** Doğrusal Regresyon. Model, test kümesine bakılmadan en düşük CV RMSE'ye göre seçildi. Test R² = **0.9277**, RMSE = **21,070 USD**, MAE = **13,508 USD**.

![08_model_karsilastirma.png](figures/08_model_karsilastirma.png)

![09_gercek_vs_tahmin.png](figures/09_gercek_vs_tahmin.png)

![10_hiperparametre.png](figures/10_hiperparametre.png)

