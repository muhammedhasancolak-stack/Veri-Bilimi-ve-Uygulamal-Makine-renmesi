import pandas as pd
import numpy as np

ham_veri = {
    'Gozlem_ID': [1, 2, 3, 4, 5],
    'Sicaklik': [22.5, np.nan, 21.0, 24.2, np.nan],
    'Basinc': [1012, 1010, np.nan, 1015, 1011]
}

df = pd.DataFrame(ham_veri)

df['Sicaklik'] = df['Sicaklik'].fillna(df['Sicaklik'].mean())
df['Basinc'] = df['Basinc'].fillna(df['Basinc'].median())

df_filtrelenmis = df[df['Sicaklik'] > 22.0]

print(df_filtrelenmis)