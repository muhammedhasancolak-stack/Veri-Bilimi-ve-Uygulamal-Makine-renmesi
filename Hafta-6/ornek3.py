import seaborn as sns
import matplotlib.pyplot as plt

df = sns.load_dataset('penguins').dropna()

plt.figure(figsize=(9, 6))
sns.regplot(x='flipper_length_mm', y='body_mass_g', data=df,
            scatter_kws={'alpha': 0.6, 'color': 'steelblue'},
            line_kws={'color': 'darkred', 'linewidth': 2})
plt.title('Penguenlerde Kanat Uzunluğu ve Vücut Kütlesi Regresyon Analizi', fontsize=14)
plt.xlabel('Kanat Uzunluğu (mm)', fontsize=12)
plt.ylabel('Vücut Kütlesi (g)', fontsize=12)
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()