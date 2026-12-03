# 18. Ev Fiyatı Tahmini

**Öğrenci:** Muhammet Hasan Ali Çolak — 363425016

**Hedef:** Konutun yapısal özellikleri, oda sayısı, kat durumu ve konum verilerinden satış fiyatını tahmin etmek.

## Veri Seti: Ames Housing

- **Dosya:** [`data/ames_housing.csv`](data/ames_housing.csv)
- **Boyut:** 2930 satır (ev) × 82 sütun
- **Hedef değişken:** `SalePrice` (satış fiyatı, USD)
- **Kaynak:** Dean De Cock (2011), *Ames, Iowa: Alternative to the Boston Housing Data as an End of Semester Regression Project*, Journal of Statistics Education 19(3). Ames (Iowa, ABD) şehrinde 2006–2010 yılları arasındaki konut satışları.

## Proje Planıyla Eşleşen Sütunlar

| Proje gereksinimi | İlgili sütunlar |
|---|---|
| Yapısal özellikler | `Gr Liv Area`, `Total Bsmt SF`, `Lot Area`, `Year Built`, `Overall Qual`, `Bldg Type`, `Garage Area` |
| Oda sayısı | `TotRms AbvGrd`, `Bedroom AbvGr`, `Full Bath`, `Half Bath`, `Kitchen AbvGr` |
| Kat durumu | `House Style` (1 katlı, 2 katlı, 1.5 katlı…), `1st Flr SF`, `2nd Flr SF` |
| Konum | `Neighborhood` (28 mahalle), `MS Zoning`, `Condition 1/2` |

## Proje Adımlarına Uygunluk

1. **Veri Hazırlama:** Gerçek eksik değerler içerir (`Lot Frontage` 490, `Garage *` ~159, `Mas Vnr Area` vb.); çok sayıda kategorik değişken (kodlama için); `Gr Liv Area` > 4000 olup düşük fiyatlı bilinen aykırı/hatalı kayıtlar bulunur.
2. **EDA:** `SalePrice` sağa çarpık dağılımlı (histogram, log dönüşümü); `Overall Qual` ve `Gr Liv Area` ile güçlü korelasyon (scatter).
3. **Modelleme:** Doğrusal, Polinomsal ve KNN regresyonu için uygun sayısal özellikler.
4. **Değerlendirme:** R², RMSE ve Cross-Validation için yeterli örnek sayısı.

## Hızlı Başlangıç

```python
import pandas as pd

df = pd.read_csv("data/ames_housing.csv")
print(df.shape)                 # (2930, 82)
print(df["SalePrice"].describe())
print(df.isna().sum().sort_values(ascending=False).head(10))
```

> Not: Bazı kategorik sütunlarda `NA` "yok" anlamına gelir (ör. `Pool QC` = havuz yok, `Alley` = ara sokak yok). Bunlar gerçek eksik veri değildir; veri hazırlama aşamasında `"None"` gibi bir kategoriyle doldurulmalıdır.
