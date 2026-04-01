# 🖼️ Görüntü İşleme Uygulaması — Proje Raporu

## 1. Proje Bilgileri

| Alan | Bilgi |
|---|---|
| **Proje Adı** | Görüntü İşleme Uygulaması |
| **Geliştirici** | Orkun |
| **Tarih** | Nisan 2026 |
| **Programlama Dili** | Python 3 |
| **Arayüz Kütüphanesi** | PyQt5 |
| **Görüntü İşleme** | OpenCV (cv2) |
| **Ek Kütüphaneler** | NumPy, Matplotlib, Pillow |

---

## 2. Projenin Amacı

Bu proje, görüntü işleme tekniklerini grafiksel bir kullanıcı arayüzü (GUI) üzerinden kullanıcıya sunmak amacıyla geliştirilmiştir. Uygulama, hem dosyadan yüklenen görüntüler üzerinde hem de kameradan alınan canlı görüntüler üzerinde **gerçek zamanlı** filtre uygulanmasını sağlar.

---

## 3. Kullanılan Teknolojiler ve Kütüphaneler

### 3.1 PyQt5 (Arayüz)
- Modern, karanlık tema (Catppuccin Mocha) ile tasarlanmış kullanıcı arayüzü
- Menü çubuğu, durum çubuğu, grup kutuları ve slider bileşenleri
- Responsive (duyarlı) tasarım

### 3.2 OpenCV (Görüntü İşleme)
- Kamera erişimi ve kare yakalama
- 25+ farklı görüntü işleme filtresi
- Renk uzayı dönüşümleri
- Morfolojik işlemler

### 3.3 NumPy
- Matris/dizi işlemleri
- Çekirdek (kernel) tanımları
- Piksel düzeyinde matematiksel işlemler

### 3.4 Matplotlib
- Histogram görselleştirme
- Gerçek zamanlı grafik güncelleme

---

## 4. Uygulama Özellikleri

### 4.1 Kamera Desteği
- **Başlat** butonu ile kamera açılır ve canlı görüntü alınır (~30 FPS)
- **Durdur** butonu ile kamera durdurulur ve kaynaklar serbest bırakılır
- Kamera açılamadığında kullanıcıya uyarı mesajı gösterilir

### 4.2 Görüntü Dosyası İşleme
- PNG, JPG, JPEG, BMP, TIFF, WebP formatlarını destekler
- Dosya diyaloğu ile kolay seçim
- İşlenmiş görüntüyü farklı formatlarda kaydetme

### 4.3 Filtreler (25 Adet)

| # | Filtre | Açıklama |
|---|--------|----------|
| 1 | Orijinal | İşlem uygulanmaz |
| 2 | Gri Tonlama | BGR → Grayscale dönüşümü |
| 3 | Gauss Bulanıklaştırma | Gaussian kernel ile yumuşatma |
| 4 | Medyan Bulanıklaştırma | Medyan filtresi (tuz-biber gürültüsü) |
| 5 | Bilateral Filtre | Kenar koruyucu yumuşatma |
| 6 | Kenar Algılama (Canny) | Canny edge detection |
| 7 | Kenar Algılama (Sobel) | Sobel gradyan operatörü |
| 8 | Kenar Algılama (Laplacian) | İkinci türev tabanlı kenar algılama |
| 9 | Keskinleştirme | Sharpening kernel |
| 10 | Kabartma (Emboss) | 3D kabartma efekti |
| 11 | Negatif (Ters Çevirme) | Bitwise NOT |
| 12 | Eşikleme (Threshold) | Binary thresholding |
| 13 | Adaptif Eşikleme | Bölgesel adaptive thresholding |
| 14 | Histogram Eşitleme | Kontrast iyileştirme (YCrCb) |
| 15 | Sepia Filtresi | Vintage efekti |
| 16 | Karikatür Efekti | Bilateral + edge combination |
| 17 | Kalem Çizimi (Sketch) | Pencil sketch efekti |
| 18 | Morfolojik Genişletme | Dilation |
| 19 | Morfolojik Aşındırma | Erosion |
| 20 | Morfolojik Açma | Opening (Erosion + Dilation) |
| 21 | Morfolojik Kapama | Closing (Dilation + Erosion) |
| 22 | HSV Dönüşümü | BGR → HSV renk uzayı |
| 23 | LAB Dönüşümü | BGR → CIE LAB renk uzayı |
| 24 | Pikselleştirme | Mozaik efekti |
| 25 | Renk Azaltma | Poster efekti (renk kuantizasyonu) |

### 4.4 Parametre Ayarları
- **Parametre 1:** Çekirdek boyutu, eşik değeri vb. (filtreye göre değişir)
- **Parametre 2:** Üst eşik, sigma, iterasyon sayısı vb.
- **Parlaklık:** -100 ile +100 arası ayarlanabilir
- **Kontrast:** 1.0x – 3.0x arası ayarlanabilir
- **Gri Tonlama Checkbox:** Herhangi bir filtreyle birlikte gri tonlama uygulama

### 4.5 Histogram Analizi
- Gerçek zamanlı histogram görselleştirme
- Renkli görüntüler için BGR kanalları ayrı ayrı gösterilir
- Gri tonlama görüntüler için tek kanallı histogram

### 4.6 Kullanıcı Arayüzü
- **Sol Panel:** Kontroller (kamera, filtre, parametreler, histogram)
- **Sağ Panel:** Orijinal ve işlenmiş görüntü yan yana
- **Menü Çubuğu:** Dosya işlemleri ve yardım
- **Durum Çubuğu:** Anlık bilgi mesajları
- **Klavye Kısayolları:** Ctrl+O (Aç), Ctrl+S (Kaydet), Ctrl+Q (Çıkış)

---

## 5. Teknik Detaylar

### 5.1 Mimari
```
main.py
├── HistogramWidget     → Matplotlib tabanlı histogram bileşeni
└── ImageProcessingApp  → Ana uygulama penceresi (QMainWindow)
    ├── Kamera yönetimi (QTimer ile 33ms aralıkla kare yakalama)
    ├── Filtre motoru (_process_filter)
    ├── Parametre yönetimi (slider callbacks)
    └── Dosya I/O (load/save)
```

### 5.2 Kamera İşleyişi
1. `cv2.VideoCapture(0)` ile kamera açılır
2. `QTimer` ile her 33ms'de (≈30 FPS) `update_frame()` çağrılır
3. Her karede:
   - Orijinal görüntü sol panelde gösterilir
   - Seçilen filtre uygulanır
   - İşlenmiş görüntü sağ panelde gösterilir
   - Histogram güncellenir
4. Durdur butonuna basılınca `camera.release()` ile kaynaklar serbest bırakılır

### 5.3 Filtre Uygulanma Sırası
1. Parlaklık ve kontrast ayarlanması (`cv2.convertScaleAbs`)
2. Gri tonlama ön işleme (checkbox aktifse)
3. Seçilen filtrenin uygulanması
4. Sonucun ekranda gösterilmesi

---

## 6. Kurulum ve Çalıştırma

### 6.1 Gereksinimler
- Python 3.8+
- Kamera (isteğe bağlı, dosya yükleme ile de çalışır)

### 6.2 Kurulum
```bash
pip install -r requirements.txt
```

### 6.3 Çalıştırma
```bash
python main.py
```

---

## 7. Kullanım Kılavuzu

### Adım 1: Uygulama Başlatma
`python main.py` komutu ile uygulamayı başlatın.

### Adım 2: Görüntü Kaynağı Seçme
- **Kamera:** "▶️ Başlat" butonuna tıklayın
- **Dosya:** "📂 Görüntü Yükle" butonuna tıklayın

### Adım 3: Filtre Seçme
Filtre Seçimi bölümündeki açılır menüden istediğiniz filtreyi seçin.

### Adım 4: Parametre Ayarlama
Slider'ları kullanarak filtre parametrelerini, parlaklık ve kontrastı ayarlayın.

### Adım 5: Kaydetme
İşlenmiş görüntüyü "💾 Görüntü Kaydet" butonu ile kaydedin.

---

## 8. Ekran Görüntüleri

> Proje tesliminde video kaydı ile birlikte ekran görüntüleri eklenecektir.

---

## 9. Sonuç

Bu projede PyQt5 ve OpenCV kütüphaneleri kullanılarak kapsamlı bir görüntü işleme uygulaması geliştirilmiştir. Uygulama:

- ✅ **25 farklı filtre** ile geniş bir görüntü işleme yelpazesi sunar
- ✅ **Gerçek zamanlı kamera desteği** ile canlı görüntü işleme sağlar
- ✅ **Başlat/Durdur butonları** ile kullanıcı kontrolü sunar
- ✅ **Modern, karanlık tema** ile kullanıcı dostu arayüz sağlar
- ✅ **Parametre ayarları** ile filtrelerin özelleştirilmesine olanak tanır
- ✅ **Histogram analizi** ile görüntü istatistiklerini görselleştirir
- ✅ **Dosya yükleme/kaydetme** ile kalıcı işlem yapmayı destekler

---

## 10. Kaynaklar

1. OpenCV Documentation — https://docs.opencv.org/
2. PyQt5 Documentation — https://www.riverbankcomputing.com/static/Docs/PyQt5/
3. NumPy Documentation — https://numpy.org/doc/
4. Matplotlib Documentation — https://matplotlib.org/stable/contents.html
5. Gonzalez, R. C., & Woods, R. E. (2018). *Digital Image Processing* (4th Edition). Pearson.
