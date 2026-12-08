import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

np.random.seed(42)
kategoriler = np.repeat(['Kontrol Grubu', 'Düşük Doz', 'Yüksek Doz'], 50)
degerler = np.concatenate([
    np.random.normal(50, 10, 50),
    np.random.normal(65, 12, 50),
    np.random.normal(80, 8, 50)
])
df = pd.DataFrame({'Grup': kategoriler, 'Skor': degerler})

plt.figure(figsize=(8, 6))
sns.barplot(x='Grup', y='Skor', data=df, palette='muted', errorbar=('ci', 95), capsize=0.1)
plt.title('Deneysel Gruplar Arası Ortalama Skor Karşılaştırması (%95 GA)', fontsize=14)
plt.xlabel('Tedavi Protokolü', fontsize=12)
plt.ylabel('Klinik İyileşme Skoru', fontsize=12)
plt.tight_layout()
plt.show()