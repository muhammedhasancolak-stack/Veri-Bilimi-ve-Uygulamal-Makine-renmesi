import matplotlib.pyplot as plt
import numpy as np

x = np.linspace(0, 10, 100)
y = np.sin(x) * np.exp(-0.1 * x)

plt.figure(figsize=(10, 5))
plt.plot(x, y, color='midnightblue', linewidth=2, linestyle='--', marker='o', markevery=10)
plt.title('Sönümlenmiş Sinüs Dalgası: Eğilim Analizi', fontsize=14, fontweight='bold')
plt.xlabel('Zaman (t)', fontsize=12)
plt.ylabel('Genlik (A)', fontsize=12)
plt.grid(True, linestyle='--', alpha=0.7)
plt.tight_layout()
plt.show()