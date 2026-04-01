# 🖼️ Görüntü İşleme Dersi - Vize Projesi

**Öğrenci Adı Soyadı:** Orkun
**Ders:** Görüntü İşleme

## 📌 Proje Hakkında
Bu proje, Görüntü İşleme dersi vize ödevi kapsamında geliştirilmiş, **PyQt5** ve **OpenCV** tabanlı grafik arayüzlü (GUI) bir görüntü işleme uygulamasıdır. Konsol uygulaması yerine, gerçek dünya senaryolarına uygun tam kapsamlı bir "Arayüzlü Uygulama" olarak tasarlanmıştır.

## 🎯 İstenen Özellikler ve Karşılananlar:
- ✅ **Arayüz (GUI) Zorunluluğu:** PyQt5 kullanılarak modern, kullanıcı dostu ve akıcı bir arayüz geliştirildi.
- ✅ **Başlat ve Durdur Butonları:** Kameradan canlı görüntü almak (Başlat) ve kapatmak (Durdur) için fonksiyonel kontrol sağlandı.
- ✅ **Kullanıcı Dostu Tasarım:** Karmaşık parametreler (eşik değeri, parlaklık vb.) anlaşılır "Slider" ve "Buton" mantığıyla interaktif hale getirildi. 
- ✅ **Gerçek Uygulama Mantığı:** Görüntü filtreleme, boyutlandırma, anlık histogram analizi ve ekstra **Göz/Yüz Algılama (Yapay Zeka)** özellikleri projeye entegre edildi.

## 🚀 Projeyi Çalıştırma (Çok Basit)
Hocamızın veya projeyi inceleyecek kişinin kolayca test edebilmesi için otomatik bir başlatıcı dosya eklenmiştir.

**1. Adım:** İndirdiğiniz klasör içindeki `baslat.bat` dosyasına çift tıklayın.
**2. Adım:** Script, eksik kütüphane varsa otomatik yükleyecek ve projeyi hemen arayüzlü şekilde açacaktır.


---

### 🎨 Proje İçeriğindeki Filtreler & Özellikler:
Uygulama üzerinden hem bilgisayarınızdaki bir fotoğrafı yükleyerek hem de **kameradan canlı modda (30 fps) çalıştırarak** aşağıdaki işlemleri yapabilirsiniz:
1. **Temel:** Gri Tonlama, Negatif (Ters Çevirme)
2. **Kestirim & Bulanıklaştırma:** Gauss Bulanıklaştırması (Gürültü Yok Etme)
3. **Kenar Algılama:** Canny Edge Detection
4. **Resim Geliştirme:** Keskinleştirme, Parlaklık & Kontrast Slider'ları
5. **Eşikleme (Tahresholding):** Binary Eşikleme
6. **Bonus (Yapay Zeka):** Haar Cascade kullanılarak insan gözünü hedefe alma, karikatürleştirme, mozaikleme(pikselleştirme) ve kalem çizimi efekti.

*(Detaylı proje raporuna klasör içerisindeki `RAPOR.md` dosyasından ulaşabilirsiniz.)*
