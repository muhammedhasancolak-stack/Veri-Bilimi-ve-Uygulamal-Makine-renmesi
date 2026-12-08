import pandas as pd

veri = pd.DataFrame({
    'Birim': ['A', 'B', 'A', 'B', 'A', 'C', 'C'],
    'Deney_Sonucu': [12.4, 15.3, 11.2, 14.8, 13.1, 9.5, 10.2],
    'Hata_Payi': [0.1, 0.2, 0.15, 0.25, 0.1, 0.3, 0.2]
})

istatistiksel_ozet = veri.groupby('Birim').agg(
    Gozlem_Sayisi=('Deney_Sonucu', 'count'),
    Ortalama_Sonuc=('Deney_Sonucu', 'mean'),
    Maksimum_Hata=('Hata_Payi', 'max'),
    Varyans=('Deney_Sonucu', 'var')
).reset_index()

print(istatistiksel_ozet)