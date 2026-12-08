from scipy import stats

orneklem_notlari = [68, 72, 65, 80, 75, 78, 82, 69, 74, 77]
beklenen_populasyon_ortalamasi = 65
anlamlilik_duzeyi_alpha = 0.05

t_istatistigi, p_degeri = stats.ttest_1samp(orneklem_notlari, popmean=beklenen_populasyon_ortalamasi)

print(f"T-İstatistiği: {t_istatistigi:.3f}")
print(f"p-değeri: {p_degeri:.4f}")

if p_degeri <= anlamlilik_duzeyi_alpha:
    print("Sonuç: p <= alfa olduğu için Sıfır Hipotezi (H0) REDDEDİLİR.")
    print("Yorum: Örneklem ortalaması ile 65 arasında istatistiksel olarak anlamlı bir fark vardır (H1 kabul edilir).")
else:
    print("Sonuç: p > alfa olduğu için Sıfır Hipotezi (H0) REDDEDİLEMEZ.")
    print("Yorum: Anlamlı bir fark olduğunu söylemek için yeterli kanıt yoktur.")