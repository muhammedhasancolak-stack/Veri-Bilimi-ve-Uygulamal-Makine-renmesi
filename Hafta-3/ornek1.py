import numpy as np

matris_A = np.array([[1.5, 2.3], [3.1, 4.2]])
matris_B = np.array([[5.0, 1.1], [2.2, 3.4]])

nokta_carpim = np.dot(matris_A, matris_B)

rastgele_veri = np.random.normal(0, 1, 1000)
ortalama = np.mean(rastgele_veri)
standart_sapma = np.std(rastgele_veri)

print(nokta_carpim)
print(f"Ortalama: {ortalama:.4f}, Standart Sapma: {standart_sapma:.4f}")