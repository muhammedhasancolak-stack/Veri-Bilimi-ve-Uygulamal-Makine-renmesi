import numpy as np
from scipy.stats import skew, kurtosis

veri_sol = [10, 80, 85, 90, 95, 98, 100]

carpiklik_degeri = skew(veri_sol)
basiklik_degeri = kurtosis(veri_sol)

print(f"Çarpıklık (Skewness): {carpiklik_degeri:.3f}")
print(f"Basıklık (Kurtosis): {basiklik_degeri:.3f}")

if carpiklik_degeri < 0:
    print("Yorum: Dağılım negatif (sola) çarpıktır.")