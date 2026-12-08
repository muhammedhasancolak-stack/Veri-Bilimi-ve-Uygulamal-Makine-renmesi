import pandas as pd
import numpy as np

df_hastalar = pd.DataFrame({
    'Hasta_ID': range(101, 106),
    'Yas': [25, 45, 65, 30, 80],
    'Kandaki_Madde_Orani': [0.5, 1.2, 2.5, 0.8, 3.1]
})

yas_gruplari = [0, 35, 60, 100]
yas_etiketleri = ['Genc', 'Orta_Yasli', 'Yasli']
df_hastalar['Yas_Grubu'] = pd.cut(df_hastalar['Yas'], bins=yas_gruplari, labels=yas_etiketleri)

z_skoru_hesapla = lambda x: (x - np.mean(x)) / np.std(x)
df_hastalar['Normalize_Madde_Orani'] = z_skoru_hesapla(df_hastalar['Kandaki_Madde_Orani'])

print(df_hastalar)