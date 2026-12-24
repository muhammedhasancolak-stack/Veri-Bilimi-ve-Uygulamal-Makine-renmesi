# Ev Fiyatı Tahmini — Proje Raporu

**Öğrenci:** Muhammet Hasan Ali Çolak — 363425016
**Ders:** Veri Bilimi ve Uygulamalı Makine Öğrenmesi
**Proje:** 18. Ev Fiyatı Tahmini

## Özet

Konutun yapısal özellikleri, oda sayısı, kat durumu ve konumundan satış fiyatı tahmin edildi. Üç model karşılaştırıldı: Doğrusal Regresyon, Polinomsal Regresyon ve KNN Regresyon. Seçim 5-katlı Cross-Validation'a göre yapıldı ve **Doğrusal Regresyon** seçildi. Bu model test kümesinde **R² = 0.928**, **RMSE ≈ 21,070 USD** elde etti. Model, JSON girdi alan bir FastAPI servisi ile sunuldu.

## 1. Veri

- **Kaynak:** Ames Housing (De Cock, 2011, *Journal of Statistics Education* 19(3)). Ames, Iowa'da 2006–2010 arasındaki konut satışları.
- **Boyut:** 2930 ev × 82 sütun. Projenin 4 hedef grubuna uygun 27 sütun seçildi:
  - **Yapısal:** yaşam alanı, bodrum, arsa, garaj, kalite, yapım yılı, mutfak kalitesi
  - **Oda sayısı:** toplam oda, yatak odası, banyolar
  - **Kat durumu:** ev stili (1 katlı, 2 katlı, 1.5 katlı…), 1. ve 2. kat alanları
  - **Konum:** mahalle (28 mahalle), imar bölgesi

## 2. Veri Hazırlama ([detay](veri_hazirlama.md))

- **Eksik değerler:**
  - `cephe_genisligi`'nde 490 eksik vardı; aynı mahalledeki evlerin medyanı ile dolduruldu.
  - Bodrum/garaj sütunlarındaki eksikler "yapı yok" anlamında 0 ile dolduruldu.
- **Aykırı / hatalı ilanlar:** 7 kayıt çıkarıldı (2930 → 2923).
  - 5 ev 4000 ft²'den büyük. Bunların 3'ü kısmi satış olduğu için fiyatı hatalı, 2'si aşırı lüks.
  - 2 ilan, log(fiyat) üzerinde 3×IQR dışında kalıyordu.
- **Kodlama:**
  - Mutfak kalitesi sıralı kodlandı (Po=1 … Ex=5).
  - Mahalle, ev stili, bina tipi ve imar bölgesi One-Hot kodlandı (pipeline içinde).
- **Türetilen özellikler:**
  - `toplam_alan`, `toplam_banyo`, `bina_yasi`, `yenileme_yasi`, `ikinci_kat_var`
  - `log_arsa_alani` (arsa alanının çarpıklığı ≈ 14 idi)

## 3. İstatistik ve EDA ([detay](eda_ozet.md))

- **Fiyat dağılımı:** ortalama 180,526 USD, medyan 160,000 USD.
  - Ortalama > medyan; dağılım **sağa çarpık** (çarpıklık 1.60).
  - log dönüşümünden sonra çarpıklık 0.12'ye iniyor. Bu nedenle modeller `log(1+fiyat)` üzerinde eğitildi.
- **Fiyatla en güçlü ilişkiler:**
  - toplam alan r = 0.82, genel kalite r = 0.80, yaşam alanı r = 0.72
  - bina yaşı r = −0.56 (eski ev daha ucuz)
  - Yatak odası sayısı tek başına zayıf (r = 0.14). Oda sayısının etkisi büyük ölçüde alan üzerinden geliyor.
- **Konum çok belirleyici:**
  - En pahalı mahalleler (medyan): StoneBr 319k, NridgHt 318k, NoRidge 302k
  - En ucuz mahalleler (medyan): MeadowV 88k, BrDale 106k, IDOTRR 107k
- **Kat durumu:** 2 katlı ve 2.5 katlı evler 1 katlı evlerden daha pahalı.

| | |
|---|---|
| ![](figures/01_fiyat_histogram.png) | ![](figures/02_korelasyon_bar.png) |
| ![](figures/04_scatter_grafikleri.png) | ![](figures/07_mahalle_kutu.png) |

## 4. Modelleme ([detay](modelleme.md))

- %80 eğitim (2338 ev) / %20 test (585 ev) olarak ayrıldı.
- Her model bir `Pipeline` içinde (ölçekleme + One-Hot + model). Böylece test verisinden bilgi sızmıyor.

| Model (varsayılan) | Eğitim R² | Test R² | Test RMSE (USD) |
|---|---|---|---|
| Doğrusal Regresyon | 0.931 | 0.928 | 21,070 |
| Polinomsal Regresyon (derece 2) | 0.947 | 0.919 | 22,305 |
| KNN (k=5) | 0.931 | 0.900 | 24,808 |

Polinomsal modelde eğitim skoru yüksek, test skoru düşük. Bu, **overfitting** işaretidir.

## 5. Değerlendirme ve İyileştirme ([detay](degerlendirme.md))

**Cross-Validation ile overfitting kontrolü:**
- Düzenlileştirmesiz polinom modeli 5 katın birinde çöktü (ortalama CV R² negatif). Çöküş neredeyse tamamen tek bir evden geliyor: gerçek fiyatı 200,500 USD olan sıra dışı bir eve yaklaşık 66 milyon USD tahmin etti. O ev çıkarılınca aynı katın R² değeri 0.886.
- Doğrusal modelde eğitim ve CV R² arasındaki fark yalnızca 0.007; model kararlı.

**GridSearchCV ile hiperparametre optimizasyonu:**
- **Polinomsal + Ridge:** derece ∈ {2,3}, α ∈ {1…3000}. En iyi: derece 2, α=30.
  - Çöküşü asıl önleyen Ridge oldu. Ortalama CV RMSE (USD): log dönüşümü ve Ridge yokken 1,261,547; yalnızca log ile 633,461; yalnızca Ridge ile 23,098; ikisiyle birlikte 21,794.
  - Derece 3 her α değerinde daha kötü sonuç verdi.
- **Doğrusal:** düz doğrusal regresyonun hiperparametresi yok. Ridge'li hali de denendi (en iyi α = 0.1); CV RMSE yalnızca 5 USD değişti (21,456), bu yüzden düz model korundu ([notebook](../notebooks/Ev_Fiyati_Tahmini.ipynb), bölüm 4.3).
- **KNN:** k ∈ [2,30], ağırlık, mesafe metriği. En iyi: k=10, mesafe ağırlıklı, Manhattan (p=1).

| Model | Test R² (önce → sonra) | Test RMSE (önce → sonra) | CV RMSE |
|---|---|---|---|
| Doğrusal Regresyon | 0.928 → 0.928 | 21,070 → 21,070 | **21,461** |
| Polinomsal + Ridge (d=2, α=30) | 0.919 → **0.931** | 22,305 → **20,603** | 21,794 |
| KNN (k=10, distance, p=1) | 0.900 → **0.911** | 24,808 → **23,346** | 24,564 |

**Model seçimi:** Seçim test kümesine bakılmadan, en düşük **CV RMSE**'ye göre yapıldı ve Doğrusal Regresyon kazandı.
- Polinom + Ridge test kümesinde biraz daha iyi çıktı. Ancak fark CV'nin standart sapmasından (≈1,300 USD) küçük.
- Daha basit ve yorumlanabilir model tercih edildi.

![](figures/08_model_karsilastirma.png)
![](figures/09_gercek_vs_tahmin.png)
![](figures/10_hiperparametre.png)

## 6. API

`uvicorn src.api:app --reload` ile başlatılır. Swagger arayüzü: `http://127.0.0.1:8000/docs`

| Uç nokta | Açıklama |
|---|---|
| `POST /tahmin` | Ev özelliklerini JSON alır, tahmini fiyatı ve ±RMSE aralığını döndürür |
| `GET /model` | Model adı, test metrikleri, geçerli mahalle/ev stili listeleri |
| `GET /saglik` | Servis durumu |

Örnek istek:

```json
{"yasam_alani": 1500, "bodrum_alani": 1000, "arsa_alani": 9000, "genel_kalite": 6,
 "mutfak_kalitesi": "Gd", "yapim_yili": 1995, "toplam_oda": 7, "yatak_odasi": 3,
 "tam_banyo": 2, "yarim_banyo": 1, "ev_stili": "2Story", "birinci_kat_alani": 800,
 "ikinci_kat_alani": 700, "mahalle": "CollgCr", "garaj_kapasitesi": 2, "somine_sayisi": 1}
```

Yanıt:

```json
{"tahmini_fiyat": 179200.0, "para_birimi": "USD", "tahmini_aralik": [158100.0, 200300.0], "model": "Doğrusal Regresyon"}
```

## 7. Sonuç ve Sınırlılıklar

**Sonuç:**
- Fiyatı en çok **toplam alan**, **genel kalite** ve **konum (mahalle)** belirliyor.
- Log dönüşümlü hedefle eğitilen doğrusal model, varyansın yaklaşık %93'ünü açıklıyor.

**Sınırlılıklar:**
- Veri 2006–2010 yıllarına ve tek bir ABD şehrine ait. Model başka şehirlere ve güncel fiyatlara doğrudan genellenemez.
- Çok pahalı evlerde (> 400k USD) hata artıyor; bu aralıkta örnek sayısı az.
- Cephe genişliğinin mahalle medyanı, veri bölünmeden önce hesaplandı. Yalnızca eğitim verisiyle hesaplanınca test RMSE 21,070 yerine 21,068 USD çıkıyor; sonuca etkisi yok. Ölçekleme ve kodlama yalnızca eğitim setinden öğreniliyor.
