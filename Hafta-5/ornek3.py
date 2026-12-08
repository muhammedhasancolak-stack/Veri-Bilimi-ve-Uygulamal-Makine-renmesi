import numpy as np
import pandas as pd

calisma_saati = [2, 3, 5, 7, 9]
sinav_notu = [40, 50, 65, 80, 95]

veri_cercevesi = pd.DataFrame({'Calisma_Saati': calisma_saati, 'Sinav_Notu': sinav_notu})

kovaryans_matrisi = veri_cercevesi.cov()
korelasyon_matrisi = veri_cercevesi.corr(method='pearson')

print("--- Kovaryans Matrisi ---")
print(kovaryans_matrisi)
print("\n--- Korelasyon Matrisi ---")
print(korelasyon_matrisi)