import seaborn as sns
import matplotlib.pyplot as plt

# Penguen veri setini yükle ve eksik verileri temizle
df = sns.load_dataset('penguins').dropna()

# Çok değişkenli grafik alanını (JointGrid) oluştur ve boyutunu ayarla
g = sns.JointGrid(
    data=df, 
    x="bill_length_mm", 
    y="bill_depth_mm", 
    hue="species", 
    palette="Set2",
    height=7
)

# Ortadaki ana saçılım (scatter) grafiğini çizdir
g.plot_joint(sns.scatterplot, s=80, alpha=0.8, edgecolor="white", linewidth=1)

# Üst ve sağ kenarlardaki yoğunluk (KDE) grafiklerini çizdir
g.plot_marginals(sns.kdeplot, fill=True, alpha=0.5, linewidth=1.5)

# Eksen isimlerini ayarla
g.set_axis_labels('Gaga Uzunluğu (mm)', 'Gaga Derinliği (mm)', fontsize=12)

# Başlığı pencere dışına taşmayacak şekilde ekle (y parametresi kaldırıldı)
g.fig.suptitle('Çok Değişkenli Analiz: Gaga Uzunluğu ve Derinliği Marjinal Dağılımı', fontsize=13, fontweight='bold')

# Grafiği başlığa yer kalacak şekilde otomatik hizala
g.fig.tight_layout()
g.fig.subplots_adjust(top=0.92)

plt.show()

'''
HATALI: The code snippet provided is a complete and functional example of creating a joint plot using Seaborn's JointGrid. It loads the penguins dataset, cleans it by dropping missing values, and then creates a scatter plot with marginal KDE plots for bill length and depth, colored by species. The title and axis labels are set appropriately, and the layout is adjusted to ensure the title fits well.
grafikte başlığı eklerken, `y` parametresi kaldırıldı ve başlık boyutu ve kalınlığı ayarlandı. Ayrıca, `tight_layout()` ve `subplots_adjust()` kullanılarak başlığın grafiğe sığması sağlandı. Bu kod, çok değişkenli analiz için etkili bir görselleştirme sunar.
import seaborn as sns
import matplotlib.pyplot as plt

df = sns.load_dataset('penguins').dropna()

g = sns.JointGrid(data=df, x="bill_length_mm", y="bill_depth_mm", hue="species", palette="Set2")
g.plot_joint(sns.scatterplot, s=80, alpha=0.8, edgecolor="white", linewidth=1)
g.plot_marginals(sns.kdeplot, fill=True, alpha=0.5, linewidth=1.5)

g.fig.suptitle('Çok Değişkenli Analiz: Gaga Uzunluğu ve Derinliği Marjinal Dağılımı', fontsize=16, y=1.02)
g.set_axis_labels('Gaga Uzunluğu (mm)', 'Gaga Derinliği (mm)', fontsize=12)
plt.show()

'''