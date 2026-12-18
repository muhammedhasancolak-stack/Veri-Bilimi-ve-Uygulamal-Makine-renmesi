# Adım 1 — Veri Hazırlama Özeti

- Ham veri: **2930** satır; seçilen sütun sayısı: **28**
- Temiz veri: **2923** satır, **22** özellik + hedef

## Doldurulan eksik değerler

| Sütun | Eksik sayısı | Yöntem |
|---|---|---|
| cephe_genisligi | 490 | Mahalle medyanı |
| bodrum_yarim_banyo | 2 | 0 (yapı yok) |
| bodrum_tam_banyo | 2 | 0 (yapı yok) |
| bodrum_alani | 1 | 0 (yapı yok) |
| garaj_alani | 1 | 0 (yapı yok) |
| garaj_kapasitesi | 1 | 0 (yapı yok) |

## Çıkarılan aykırı kayıtlar

- yasam_alani > 4000 ft²: **5** kayıt
- log(fiyat) 3×IQR dışı: **2** kayıt

## Türetilen özellikler

- `toplam_alan` = yaşam alanı + bodrum alanı
- `toplam_banyo` = tam + 0.5·yarım (bodrum dahil)
- `ikinci_kat_var` = ikinci kat alanı > 0
- `bina_yasi` = satış yılı − yapım yılı
- `yenileme_yasi` = satış yılı − yenileme yılı
- `log_arsa_alani`, `log_cephe_genisligi` = log(1+x); arsa alanı çok çarpık (çarpıklık ≈ 14)
- `mutfak_kalitesi` sıralı kodlandı (Po=1 … Ex=5)
