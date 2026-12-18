# Web Sitesi Olarak Yayınlama (Deploy) Planı

**Amaç:** Ev Fiyatı Tahmini projesini, herkesin tarayıcıdan açıp kullanabileceği bir web sitesi olarak yayınlamak. Ziyaretçi ev özelliklerini bir formdan girer ve tahmini fiyatı anında görür. Aynı adreste proje sonuçları ve grafikler de yer alır.

## 1. Mimari

Tek servis, tek adres. FastAPI hem web sayfasını hem de API'yi sunar. Ayrı bir frontend sunucusu gerekmez ve CORS sorunu oluşmaz.

```
Tarayıcı ──► https://ev-fiyati-tahmini.onrender.com
              │
              ├── /                 → web/index.html  (form + sonuç + proje özeti)
              ├── /static/...       → web/ (CSS, JS)
              ├── /grafikler/...    → reports/figures/*.png
              ├── POST /tahmin      → model tahmini (JSON)
              ├── GET  /model       → metrikler + geçerli kategoriler
              ├── GET  /saglik      → sağlık kontrolü (platform kullanır)
              └── /docs             → Swagger API dökümantasyonu
                      │
                      ▼
              models/en_iyi_model.joblib  (scikit-learn pipeline)
```

| Katman | Teknoloji | Neden |
|---|---|---|
| Arayüz | Saf HTML + CSS + JavaScript (`fetch`) | Derleme adımı yok, hızlı yüklenir, kolay anlaşılır |
| Sunucu | FastAPI + Uvicorn | Mevcut API zaten FastAPI ile yazılı |
| Model | `joblib` ile kaydedilmiş sklearn pipeline | Eğitim bir kez yapılır, sunucu yalnızca tahmin yapar |
| Paketleme | Docker | Her ortamda aynı Python ve kütüphane sürümleri |
| Barındırma | **Render.com** (ücretsiz Web Service) | GitHub'a bağlanır, her `push`'ta otomatik yeniden yayınlar, HTTPS hazır |
| CI | GitHub Actions | Her `push`'ta testler çalışır; hatalı kod yayına çıkmaz |

**Alternatif barındırma** (aynı Dockerfile ile çalışır):
- **Hugging Face Spaces** (Docker Space): ücretsiz, ML projeleri için yaygın. Port 7860 olarak ayarlanır.
- **Railway / Fly.io:** benzer kurulum; ücretsiz kotaları sınırlı.

## 2. Yapılacaklar

### Aşama A — Web arayüzü (`web/`)
- [x] `index.html`: 4 bölümlü form.
  - **Yapısal:** alan, kalite, yapım yılı, garaj, mutfak
  - **Oda sayısı**
  - **Kat durumu:** ev stili, kat alanları
  - **Konum:** mahalle, imar bölgesi
- [x] Alanlar **m²** cinsinden girilir. JavaScript bunları ft²'ye çevirip API'ye gönderir (1 m² = 10.7639 ft²).
- [x] Mahalle, ev stili, bina tipi ve imar bölgesi açılır listeleri `GET /model`'den doldurulur ve Türkçe açıklamalarla gösterilir.
- [x] Sonuç kartı: tahmini fiyat, ±RMSE güven aralığı ve kullanılan model.
- [x] "Proje Hakkında" bölümü: veri seti, adımlar, model karşılaştırma tablosu ve grafikler.
- [x] Mobil uyumlu (responsive) tasarım.

### Aşama B — Sunucu (`src/api.py`)
- [x] `/` adresinde JSON yerine web sayfası sunulur.
- [x] `web/` ve `reports/figures/` statik klasör olarak bağlanır.
- [x] Port, platformun verdiği `PORT` ortam değişkeninden okunur.

### Aşama C — Paketleme
- [x] `requirements-web.txt`: sadece sunucunun ihtiyaç duyduğu kütüphaneler, **sabit sürümlerle**. Model scikit-learn 1.10.0 ile kaydedildi; sunucuda farklı bir sürüm yüklenirse model açılmayabilir.
- [x] `Dockerfile`: `python:3.13-slim` tabanlı, root olmayan kullanıcı, sağlık kontrolü.
- [x] `.dockerignore`: ham veri, testler ve git klasörü imaja girmez; imaj küçük kalır.

### Aşama D — Yayınlama
- [x] `render.yaml` (Render Blueprint): servis tanımı, ücretsiz plan, `healthCheckPath: /saglik`, otomatik deploy.
- [x] Render Blueprint ile yayınlandı: https://ev-fiyati-tahmini.onrender.com. Adımlar: Render hesabı aç → *New → Blueprint* → bu repoyu seç → *Apply*. İlk kurulum yaklaşık 3–5 dakika sürer.

### Aşama E — Kalite
- [x] GitHub Actions: her `push`'ta `pytest` çalışır.
- [x] Web sayfası için test: `/` sayfası HTML döndürüyor mu, statik dosyalar erişilebilir mi.
- [x] Temiz bir ortamda `requirements-web.txt` ile kurulum ve sunucu denendi; testler geçti.
- [x] Docker imajı GitHub Actions üzerinde başarıyla derlendi (bulut oturumunda Docker Hub indirme sınırı nedeniyle yerelde derlenemedi).

## 3. Bilinen Kısıtlar

- **Uyku modu:** Render ücretsiz planında servis 15 dakika boyunca istek almazsa uyur. Uyuduktan sonraki ilk açılış yaklaşık 30–60 saniye sürer. Sunumdan birkaç dakika önce siteyi bir kez açmak yeterli.
- **Model güncelleme:** Model yeniden eğitilirse (`python src/degerlendirme.py`), yeni `models/en_iyi_model.joblib` dosyası commit edilip push'lanır; Render otomatik olarak yeniden yayınlar.
- **Kapsam:** Veri, Ames (ABD) şehrine ve 2006–2010 yıllarına ait. Fiyatlar USD cinsinden ve o döneme göre. Sitede bu durum açıkça belirtilir.

## 4. Yerelde Deneme

```bash
pip install -r requirements-web.txt
uvicorn src.api:app --reload          # http://127.0.0.1:8000
```

Docker ile:

```bash
docker build -t ev-fiyati .
docker run -p 8000:8000 ev-fiyati     # http://127.0.0.1:8000
```
