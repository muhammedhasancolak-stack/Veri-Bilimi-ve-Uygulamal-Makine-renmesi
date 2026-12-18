# Adım 3 — Modelleme (varsayılan ayarlar)

Eğitim kümesi: 2338 ev, test kümesi: 585 ev (%80/%20, random_state=42). Hedef log1p(fiyat) üzerinde eğitildi; metrikler USD ölçeğinde.

| Model | Eğitim R² | Test R² | Eğitim RMSE | Test RMSE | Test MAE |
|---|---|---|---|---|---|
| Doğrusal Regresyon | 0.9307 | 0.9277 | 20,654 | 21,070 | 13,508 |
| Polinomsal Regresyon (derece=2) | 0.9457 | 0.9189 | 18,292 | 22,305 | 14,008 |
| KNN Regresyon (k=5) | 0.9332 | 0.8997 | 20,286 | 24,808 | 16,107 |
