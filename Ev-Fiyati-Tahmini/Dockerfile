# Ev Fiyatı Tahmini — web sitesi + API
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=8000

WORKDIR /app

# Önce bağımlılıklar: kod değişince bu katman yeniden kurulmaz (hızlı build)
COPY requirements-web.txt .
RUN pip install -r requirements-web.txt

# Sadece sunucunun ihtiyaç duyduğu dosyalar
COPY src/ src/
COPY web/ web/
COPY models/ models/
COPY reports/ reports/

# Root olmayan kullanıcı
RUN useradd --create-home uygulama && chown -R uygulama /app
USER uygulama

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
  CMD python -c "import os,urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ[\"PORT\"]}/saglik', timeout=4)"

# Render/Railway/HF gibi platformlar PORT değişkenini kendileri verir
CMD ["sh", "-c", "uvicorn src.api:app --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips='*'"]
