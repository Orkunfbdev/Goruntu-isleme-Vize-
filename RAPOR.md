# 🖼️ Görüntü İşleme Uygulaması — Vize Projesi Raporu

## 1. Proje Bilgileri

| Alan | Bilgi |
|---|---|
| **Proje Adı** | Görüntü İşleme Uygulaması |
| **Geliştirici** | Orkun |
| **Ders** | Görüntü İşleme |
| **Programlama Dili** | Python 3 |
| **Arayüz Kütüphanesi** | PyQt5 |
| **Görüntü İşleme** | OpenCV (cv2) |
| **Ek Kütüphaneler** | NumPy, Matplotlib |

---

## 2. Projenin Amacı
Bu proje, görüntü işleme tekniklerini grafiksel bir kullanıcı arayüzü (GUI) üzerinden (konsol uygulaması olmadan) profesyonel bir şekilde kullanıcıya sunmak amacıyla geliştirilmiştir. Uygulama, hem dosyadan yüklenen bilgisayardaki görüntüler üzerinde hem de kameradan alınan canlı görüntüler üzerinde **gerçek zamanlı** işlemler, analizler ve yapay zeka nesne tespitleri (insan gözü hedefleme) yapılmasına imkan tanımaktadır. 

---

## 3. Kurulum ve Çalıştırma (Hızlı Kullanım)
Farklı işletim sistemlerinde sorunsuzca çalıştırabilmeniz için komutlar aşağıda verilmiştir.

### Windows İçin:
Terminal ekranına aşağıdaki iki komutu kopyalayıp yapıştırınız:
```cmd
python -m pip install -r requirements.txt
python main.py
```

### Mac / Linux İçin:
Terminal ekranına aşağıdaki iki komutu kopyalayıp yapıştırınız:
```bash
pip3 install -r requirements.txt
python3 main.py
```

---

## 4. Uygulama Özellikleri

### 4.1 Kamera Desteği
- **Başlat** butonu ile kamera açılır ve seri bir hızda (30 FPS) canlı görüntü alınır.
- **Durdur** butonu ile aktif donanım bağlantısı kapatılır.

### 4.2 Görüntü Dosyası İşleme
- PNG, JPG, JPEG, BMP türündeki dosyalar desteklenir ve diske aynı formatlarda kayıt yapılabilir.

### 4.3 Yapay Zeka ile Göz Algılama (Bonus)
- Görüntüdeki yüz ve göz bölgesini `Haar Cascade` derin öğrenme sınıflandırıcısıyla eşzamanlı tespit edip hedefler. Sol kısımdaki "Göz algılama" kutucuğu ile istenildiği zaman açılıp kapatılabilir.

### 4.4 İstenilen Filtreler (Temel ve Efektler)

| Filtre | Tanım |
|--------|----------|
| **Orijinal** | Herhangi bir bozulma olmadan ham görüntü. |
| **Gri Tonlama** | Görüntünün BGR renk kanallarını atıp tek kanala (siyah-beyaz) çevirir. |
| **Negatif** | Piksel pikselleri 255'ten çıkararak ters çevirir. |
| **Gauss Bulanık.** | Görüntüdeki gürültüleri filtrelemek için Gaussian kernel kullanılır. |
| **Canny Kenar** | Türev tabanlı olarak keskin köşe ve kenar analizi yapar. |
| **Keskinleştirme** | Çekirdek konvolüsyonu ile detayları belirginleştirir. |
| **Eşikleme (Thres.)** | Binary Threshold işlemi yapılarak siyah beyaz sınırlaması yapılır. |
| **Karikatür Efekti** | Bilateral filtreler ve kenar belirleyici özellikleri ile çizgi roman / karikatür görünümü elde edilir. |
| **Kalem Çizimi** | Görüntü sanki bir karakalem çizimiymiş hissiyatına sokulur. |
| **Pikselleştirme** | Görüntüyü yeniden boyutlandırma interpolasyon numarası ile mozaiklendirme yapar. |

### 4.5 Parametre ve Işık Ayarları
- **Parametreler:** Çekirdek boyutları, eşik yüzdeleri gibi filtrenin temel ve ikincil argümanları sol menüden atanabilir.
- **Parlaklık & Kontrast:** Görüntülerin parlaklık/kontrast seviyeleri sürüklemeli slider arabirimleri ile serbestçe ayarlanır.

### 4.6 Gerçek Zamanlı Histogram
- İşlenen görüntünün sağ alt kısmında bir Matplotlib kanvası aracılığıyla görüntünün mevcut RGB dalga aralıklarının anlık istatistiksel grafikleri akar.

---

## 5. Teknik Mimari
Dosya **`main.py`** adında OOP mimarisine ve SOLID prensiplerine makul seviyede sadık kalınarak oluşturulmuştur. 
Uygulamayı çalıştırdığımızda _PyQt5_ ile **AnaUygulama** sınıfı ayağa kalkar, ardından `_stilleri_uygula` fonksiyonuyla tamamen özel olarak kodlanmış karanlık tema UI renk atamaları yapılır. Canlı görüntü saniyede 30 kare (33 milisaniye `QTimer`) aralıklarla `kare_yakala` döngüsüne işlenir, ilgili Matris (NumPy) dönüşümleri sağlanır.
