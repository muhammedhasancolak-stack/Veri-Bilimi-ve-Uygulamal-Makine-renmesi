# Adım 2 — İstatistik ve EDA Özeti

## Fiyat (SalePrice) betimsel istatistikleri

| İstatistik | Değer |
|---|---|
| Gözlem sayısı | 2923 |
| Ortalama | 180,526.16 |
| Medyan | 160,000.00 |
| Standart sapma | 78,459.42 |
| Minimum | 34900 |
| Maksimum | 625000 |
| Çarpıklık (ham) | 1.60 |
| Çarpıklık (log) | 0.12 |
| Basıklık (ham) | 3.85 |

Fiyat dağılımı sağa çarpıktır; log dönüşümü dağılımı normale yaklaştırır. Bu nedenle modeller `log1p(fiyat)` üzerinde eğitilir.

## Fiyatla korelasyon (en güçlüden zayıfa)

| Özellik | r |
|---|---|
| toplam_alan | 0.825 |
| genel_kalite | 0.805 |
| yasam_alani | 0.719 |
| mutfak_kalitesi | 0.676 |
| bodrum_alani | 0.658 |
| garaj_kapasitesi | 0.654 |
| birinci_kat_alani | 0.643 |
| toplam_banyo | 0.638 |
| bina_yasi | -0.565 |
| yenileme_yasi | -0.542 |
| toplam_oda | 0.498 |
| somine_sayisi | 0.476 |
| log_arsa_alani | 0.369 |
| log_cephe_genisligi | 0.335 |
| ikinci_kat_alani | 0.256 |
| yatak_odasi | 0.139 |
| genel_durum | -0.106 |
| ikinci_kat_var | 0.084 |

## Mahalleye göre medyan fiyat

- En pahalı 3: StoneBr (319,000), NridgHt (317,750), NoRidge (301,500)
- En ucuz 3: MeadowV (88,250), BrDale (106,000), IDOTRR (106,750)

## Grafikler

![01_fiyat_histogram](figures/01_fiyat_histogram.png)

![02_korelasyon_bar](figures/02_korelasyon_bar.png)

![03_korelasyon_isi_haritasi](figures/03_korelasyon_isi_haritasi.png)

![04_scatter_grafikleri](figures/04_scatter_grafikleri.png)

![05_kalite_oda_kutu](figures/05_kalite_oda_kutu.png)

![06_kat_durumu_kutu](figures/06_kat_durumu_kutu.png)

![07_mahalle_kutu](figures/07_mahalle_kutu.png)

