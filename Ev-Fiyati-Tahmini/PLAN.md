# Proje Planı — 18. Ev Fiyatı Tahmini

**Öğrenci:** Muhammet Hasan Ali Çolak — 363425016
**Ders:** Veri Bilimi ve Uygulamalı Makine Öğrenmesi

**Hedef:** Konutun yapısal özellikleri, oda sayısı, kat durumu ve konum verilerinden satış fiyatını tahmin etmek.

**Veri seti:** Ames Housing (De Cock, 2011): 2930 ev, 82 sütun, hedef değişken `SalePrice` (USD).

---

## Adımlar ve Çıktılar

Her adım, dökümandaki bir maddeye karşılık gelen ayrı bir Python betiği olarak yazıldı. Betikler sırayla çalıştırılır.

| # | Döküman maddesi | Betik | Çıktı |
|---|---|---|---|
| 1 | Veri Hazırlama | `src/veri_hazirlama.py` | `data/processed/ev_temiz.csv` |
| 2 | İstatistik ve EDA | `src/eda.py` | `reports/figures/*.png`, `reports/eda_ozet.md` |
| 3 | Modelleme | `src/modelleme.py` | `reports/model_sonuclari.csv` |
| 4 | Değerlendirme ve İyileştirme | `src/degerlendirme.py` | `models/en_iyi_model.joblib`, `reports/degerlendirme.md` |
| 5 | Sunum ve API | `src/api.py` | FastAPI servisi (`POST /tahmin`) ve `reports/RAPOR.md` |

### 1. Veri Hazırlama
- Sütun adları Türkçe ve `snake_case` olacak şekilde yeniden adlandırılır.
- Projede kullanılacak 4 gruptan özellikler seçilir: **yapısal**, **oda sayısı**, **kat durumu**, **konum**.
- **Eksik değerler:**
  - Bodrum ve garaj alanlarında `NA` "yok" anlamına gelir; bunlar `0` ile doldurulur.
  - `lot_frontage` (cephe genişliği) mahalle medyanı ile doldurulur.
  - Diğer sayısal sütunlar medyan, kategorik sütunlar mod (en sık değer) ile doldurulur.
- **Aykırı / hatalı ilanlar:**
  - `yasam_alani > 4000 ft²` olan 5 kayıt çıkarılır. Bunlardan 3'ü kısmi satış olup fiyatı hatalı, 2'si aşırı lüks. Veri setinin yazarı da bunların çıkarılmasını öneriyor.
  - log(fiyat) üzerinde 3×IQR dışında kalan aşırı düşük/yüksek ilanlar çıkarılır.
- **Türetilen özellikler:** `toplam_alan`, `bina_yasi`, `yenileme_yasi`, `toplam_banyo`, `ikinci_kat_var`.
- **Kategorik kodlama:**
  - `mutfak_kalitesi` sıralı (ordinal) kodlanır: Po=1 … Ex=5.
  - Diğer kategorikler (`mahalle`, `ev_stili`, `bina_tipi`, `imar_bolgesi`) modelleme aşamasında One-Hot kodlanır.

### 2. İstatistik ve EDA
- Fiyat için betimsel istatistikler: ortalama, medyan, standart sapma, çarpıklık, basıklık.
- Fiyatla korelasyon sıralaması ve korelasyon ısı haritası.
- Fiyat dağılımı için ham ve log dönüşümlü histogram.
- En güçlü değişkenler için scatter grafikleri.
- Mahalle, ev stili (kat durumu) ve oda sayısına göre kutu grafikleri.

### 3. Modelleme
- Eğitim/test ayrımı %80/%20 (`random_state=42`). Hedef değişken `log1p(fiyat)`.
- Tüm modeller `Pipeline` ile kurulur: ölçekleme + One-Hot kodlama + model. Böylece test verisine bilgi sızmaz.
- Eğitilecek modeller:
  1. **Doğrusal Regresyon**
  2. **Polinomsal Regresyon** (sayısal özelliklerde 2. derece)
  3. **KNN Regresyon** (k=5)

### 4. Değerlendirme ve İyileştirme
- Metrikler: **R²** ve **RMSE** (USD), test kümesi üzerinde. Ek olarak MAE.
- **5-katlı Cross-Validation** ile kararlılık ve overfitting kontrolü (eğitim ve CV skoru karşılaştırılır).
- **GridSearchCV** ile hiperparametre optimizasyonu:
  - Polinom: derece ∈ {1, 2, 3}, Ridge düzenlileştirme α.
  - KNN: k, ağırlık (`uniform`/`distance`), mesafe metriği (p=1/2).
- En iyi model `models/en_iyi_model.joblib` olarak kaydedilir.
- Grafikler: gerçek ve tahmin karşılaştırması, artıklar (residuals), model karşılaştırma.

### 5. Sunum ve API
- FastAPI servisi:
  - `POST /tahmin`: ev özelliklerini JSON olarak alır, tahmini satış fiyatını döndürür.
  - `GET /saglik`: servisin çalıştığını kontrol eder.
  - `GET /docs`: Swagger arayüzü ile canlı demo.
- `reports/RAPOR.md`: proje raporu (yöntem, bulgular, sonuçlar).

---

## Çalıştırma

```bash
pip install -r requirements.txt
python src/veri_hazirlama.py
python src/eda.py
python src/modelleme.py
python src/degerlendirme.py
uvicorn src.api:app --reload      # http://127.0.0.1:8000/docs
```
