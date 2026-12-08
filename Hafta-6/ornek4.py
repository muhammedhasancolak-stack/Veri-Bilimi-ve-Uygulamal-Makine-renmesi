import seaborn as sns
import matplotlib.pyplot as plt

df = sns.load_dataset('iris')

plt.figure(figsize=(10, 6))
sns.kdeplot(data=df, x='sepal_length', hue='species', fill=True,
            palette='crest', alpha=0.5, linewidth=2)
plt.title('İris Türlerine Göre Çanak Yaprak Uzunluğu Olasılık Yoğunluk Kestirimi (KDE)', fontsize=14)
plt.xlabel('Çanak Yaprak Uzunluğu (cm)', fontsize=12)
plt.ylabel('Yoğunluk (Probability Density)', fontsize=12)
plt.tight_layout()
plt.show()