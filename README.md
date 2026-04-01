# 🖼️ Görüntü İşleme Dersi - Vize Projesi

**Öğrenci Adı Soyadı:** Orkun
**Ders:** Görüntü İşleme

## 📌 Proje Hakkında
Bu proje, Görüntü İşleme dersi vize ödevi kapsamında geliştirilmiş, **PyQt5** ve **OpenCV** tabanlı grafik arayüzlü (GUI) bir görüntü işleme uygulamasıdır. Konsol uygulaması yerine, gerçek dünya senaryolarına uygun tam kapsamlı bir "Arayüzlü Uygulama" olarak tasarlanmıştır.

## 🚀 Projeyi Çalıştırma (Çok Basit)
Projeyi çalıştırmak için sisteminizde sadece **Python** yüklü olması yeterlidir. Hem Windows hem de Mac (macOS) / Linux için terminale aşağıdaki iki kodu sırasıyla kopyalayıp yapıştırmanız yeterlidir:

### Windows İçin:
```cmd
python -m pip install -r requirements.txt
python main.py
```

### Mac / Linux İçin:
Mac bilgisayarlarda genellikle `python3` ve `pip3` kullanılır. Terminali (Mac için: Başlat -> Terminal) açın, klasörün içine sürükleyin veya klasöre `cd` ile girip şunları yapıştırın:
```bash
pip3 install -r requirements.txt
python3 main.py
```

 *(Bu komutlar önce uygulamanın ihtiyaç duyduğu PyQt5, OpenCV, Matplotlib gibi kütüphaneleri otomatik indirir, ardından uygulamayı anında başlatır.)*

---

## 🎯 İstenen Özellikler ve Karşılananlar:
- ✅ **Arayüz (GUI) Zorunluluğu:** PyQt5 kullanılarak modern, kullanıcı dostu ve akıcı bir arayüz geliştirildi.
- ✅ **Başlat ve Durdur Butonları:** Kameradan canlı görüntü almak (Başlat) ve kapatmak (Durdur) için fonksiyonel kontrol sağlandı.
- ✅ **Kullanıcı Dostu Tasarım:** Karmaşık parametreler (eşik değeri, parlaklık vb.) anlaşılır "Slider" ve "Buton" mantığıyla interaktif hale getirildi. 
- ✅ **Gerçek Uygulama Mantığı:** Görüntü filtreleme, boyutlandırma, anlık histogram analizi ve ekstra **Göz/Yüz Algılama (Yapay Zeka)** özellikleri projeye entegre edildi.

### 🎨 Proje İçeriğindeki Filtreler & Özellikler:
Uygulama üzerinden hem bilgisayarınızdaki bir fotoğrafı yükleyerek hem de **kameradan canlı modda (30 fps) çalıştırarak** aşağıdaki işlemleri yapabilirsiniz:
1. **Temel:** Gri Tonlama, Negatif (Ters Çevirme)
2. **Kestirim & Bulanıklaştırma:** Gauss Bulanıklaştırması (Gürültü Yok Etme)
3. **Kenar Algılama:** Canny Edge Detection
4. **Resim Geliştirme:** Keskinleştirme, Parlaklık & Kontrast Slider'ları
5. **Eşikleme (Tahresholding):** Binary Eşikleme
6. **Bonus (Yapay Zeka):** Haar Cascade kullanılarak insan gözünü hedefe alma, karikatürleştirme, mozaikleme(pikselleştirme) ve kalem çizimi efekti.

*(Detaylı teknik rapor klasörün içerisinde yer almaktadır)*
