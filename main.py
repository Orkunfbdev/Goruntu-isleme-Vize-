# -*- coding: utf-8 -*-
# Görüntü İşleme Uygulaması - PyQt5 ve OpenCV ile
# Orkun tarafından geliştirildi

import sys
import os
import cv2
import numpy as np
import time

try:
    import mediapipe as mp
    MEDIAPIPE_VAR = hasattr(mp, "tasks") and hasattr(mp.tasks, "vision")
except ImportError:
    mp = None
    MEDIAPIPE_VAR = False

FACE_LANDMARKER_MODEL = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "models",
    "face_landmarker.task",
)

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QComboBox, QSlider, QFileDialog,
    QGridLayout, QAction, QMessageBox, QFrame,
    QCheckBox, QSizePolicy, QScrollArea
)
from PyQt5.QtCore import Qt, QTimer, QRectF
from PyQt5.QtGui import (
    QImage, QPixmap, QPalette, QColor, QPainter,
    QLinearGradient, QBrush, QPen, QPainterPath
)

# matplotlib histogram icin lazim
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


# -------- Renk tanimlari --------
# uygulamanin genel renk semasini buradan yonetiyoruz
KOYU_ARKAPLAN = "#0f0f14"
ANA_ARKAPLAN = "#16161e"
IKINCIL_ARKAPLAN = "#1c1c27"
UCUNCUL_ARKAPLAN = "#22222f"
KART_ARKAPLAN = "#1a1a25"
YUKSELTI_ARKAPLAN = "#252535"

INCE_KENAR = "#2a2a3a"
NORMAL_KENAR = "#33334a"
AKTIF_KENAR = "#4a4a6a"

ANA_YAZI = "#e8e8f0"
IKINCIL_YAZI = "#9898b0"
SOLUK_YAZI = "#606078"

MOR_VURGU = "#7c6fea"
MOR_HOVER = "#9488f0"
YESIL = "#5cb88a"
KIRMIZI = "#e06070"
MAVI = "#5a8fd8"
TURUNCU = "#d8a050"


def rengi_acikla(hex_renk, miktar):
    """Verilen hex rengi biraz aciklatir (hover efektleri icin)"""
    c = QColor(hex_renk)
    h, s, l, a = c.getHslF()
    c.setHslF(h, s, min(1.0, l + miktar / 100), a)
    return c.name()

def rengi_koyulastir(hex_renk, miktar):
    """Verilen hex rengi biraz koyulastirir (basma efekti icin)"""
    c = QColor(hex_renk)
    h, s, l, a = c.getHslF()
    c.setHslF(h, s, max(0.0, l - miktar / 100), a)
    return c.name()


def buton_stili_olustur(renk):
    """
    Butonlar icin stylesheet olusturur.
    Her butonun kendi rengine gore hover ve pressed durumu olsun diye
    dinamik olarak style uretiyoruz.
    """
    return f"""
        QPushButton {{
            background-color: {renk};
            color: #ffffff;
            border: none;
            border-radius: 10px;
            padding: 0 20px;
            font-size: 13px;
            font-weight: 600;
        }}
        QPushButton:hover {{
            background-color: {rengi_acikla(renk, 18)};
        }}
        QPushButton:pressed {{
            background-color: {rengi_koyulastir(renk, 15)};
        }}
        QPushButton:disabled {{
            background-color: {UCUNCUL_ARKAPLAN};
            color: {SOLUK_YAZI};
        }}
    """


# goruntunun piksel dagilimini grafik olarak gosteren widget
class HistogramAlani(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        # matplotlib figure olusturuyoruz
        self.figur = Figure(figsize=(3.5, 1.8), dpi=100)
        self.figur.patch.set_facecolor(KART_ARKAPLAN)
        self.figur.subplots_adjust(left=0.08, right=0.96, top=0.90, bottom=0.12)

        self.kanvas = FigureCanvas(self.figur)
        self.kanvas.setStyleSheet(f"background-color: {KART_ARKAPLAN}; border: none;")

        duzen = QVBoxLayout(self)
        duzen.setContentsMargins(0, 0, 0, 0)
        duzen.addWidget(self.kanvas)

    def histogrami_guncelle(self, goruntu):
        """Gelen goruntunun histogramini cizer"""
        self.figur.clear()

        if goruntu is None:
            self.kanvas.draw()
            return

        eksen = self.figur.add_subplot(111)
        eksen.set_facecolor(KART_ARKAPLAN)
        eksen.tick_params(colors=SOLUK_YAZI, labelsize=6, length=2, width=0.5)

        # eksen kenarlarini gizle, daha temiz dursun
        for kenar in eksen.spines.values():
            kenar.set_visible(False)
        eksen.grid(True, alpha=0.06, color='white')

        if len(goruntu.shape) == 3:
            # renkli goruntude 3 kanal var: mavi, yesil, kirmizi
            kanal_renkleri = ['#5a8fd8', '#5cb88a', '#e06070']
            for i, kr in enumerate(kanal_renkleri):
                hist = cv2.calcHist([goruntu], [i], None, [256], [0, 256])
                eksen.fill_between(range(256), hist.flatten(), alpha=0.12, color=kr)
                eksen.plot(hist, color=kr, linewidth=0.8, alpha=0.7)
        else:
            # gri goruntude tek kanal
            hist = cv2.calcHist([goruntu], [0], None, [256], [0, 256])
            eksen.fill_between(range(256), hist.flatten(), alpha=0.15, color=MOR_VURGU)
            eksen.plot(hist, color=MOR_VURGU, linewidth=0.8, alpha=0.8)

        eksen.set_xlim([0, 256])
        eksen.set_ylim(bottom=0)
        self.kanvas.draw()


# goruntuleri gosteren ozel panel - QPainter ile cizim yapar
class GoruntuPaneli(QFrame):
    def __init__(self, baslik="", bos_mesaj="", parent=None):
        super().__init__(parent)
        self.baslik = baslik
        self.bos_mesaj = bos_mesaj
        self.piksel_haritasi = None  # QPixmap olarak tutulan goruntu
        self.setMinimumSize(380, 300)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def goruntu_ayarla(self, cv_goruntu):
        """OpenCV formatindaki goruntuyu panelde gostermek icin cevirir"""
        if cv_goruntu is None:
            self.piksel_haritasi = None
            self.update()
            return

        yukseklik, genislik = cv_goruntu.shape[:2]

        if len(cv_goruntu.shape) == 2:
            # gri tonlama goruntu
            q_img = QImage(cv_goruntu.data, genislik, yukseklik, genislik, QImage.Format_Grayscale8)
        else:
            # renkli goruntu - opencv BGR kullanir, Qt ise RGB ister
            rgb = cv2.cvtColor(cv_goruntu, cv2.COLOR_BGR2RGB)
            q_img = QImage(rgb.data, genislik, yukseklik, 3 * genislik, QImage.Format_RGB888)

        self.piksel_haritasi = QPixmap.fromImage(q_img)
        self.update()

    def paintEvent(self, event):
        """Panelin gorunumunu cizen fonksiyon"""
        cizici = QPainter(self)
        cizici.setRenderHint(QPainter.Antialiasing)
        cizici.setRenderHint(QPainter.SmoothPixmapTransform)
        alan = QRectF(self.rect())

        # yuvarlak koseli arka plan
        yol = QPainterPath()
        yol.addRoundedRect(alan.adjusted(0.5, 0.5, -0.5, -0.5), 16, 16)
        cizici.fillPath(yol, QColor(KOYU_ARKAPLAN))
        cizici.setPen(QPen(QColor(INCE_KENAR), 1))
        cizici.drawPath(yol)

        if self.piksel_haritasi:
            # goruntuyu panele sigdirarak ciz
            bosluk = 8
            goruntu_alani = alan.adjusted(bosluk, bosluk, -bosluk, -bosluk)
            olcekli = self.piksel_haritasi.scaled(
                int(goruntu_alani.width()), int(goruntu_alani.height()),
                Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            # ortala
            x = goruntu_alani.x() + (goruntu_alani.width() - olcekli.width()) / 2
            y = goruntu_alani.y() + (goruntu_alani.height() - olcekli.height()) / 2

            # yuvarlak koseli kirpma
            kirpma = QPainterPath()
            kirpma.addRoundedRect(QRectF(x, y, olcekli.width(), olcekli.height()), 10, 10)
            cizici.setClipPath(kirpma)
            cizici.drawPixmap(int(x), int(y), olcekli)
            cizici.setClipping(False)
        else:
            # goruntu yokken bilgi mesaji goster
            cizici.setPen(QPen(QColor(SOLUK_YAZI), 1))
            font = cizici.font()
            font.setPixelSize(13)
            cizici.setFont(font)
            cizici.drawText(alan, Qt.AlignCenter, self.bos_mesaj)

        # sol ust koseye kucuk etiket
        if self.baslik:
            etiket = f"  {self.baslik}  "
            font = cizici.font()
            font.setPixelSize(10)
            font.setBold(True)
            cizici.setFont(font)
            fm = cizici.fontMetrics()
            tw = fm.horizontalAdvance(etiket)
            th = fm.height() + 6

            etiket_alani = QRectF(12, 10, tw, th)
            etiket_yolu = QPainterPath()
            etiket_yolu.addRoundedRect(etiket_alani, 6, 6)
            cizici.fillPath(etiket_yolu, QColor(YUKSELTI_ARKAPLAN + "cc"))
            cizici.setPen(QPen(QColor(NORMAL_KENAR), 0.5))
            cizici.drawPath(etiket_yolu)
            cizici.setPen(QColor(IKINCIL_YAZI))
            cizici.drawText(etiket_alani, Qt.AlignCenter, etiket)

        cizici.end()


# parametre ayarlamak icin slider + etiket + deger gosteren kontrol
class ParametreKontrol(QWidget):
    def __init__(self, etiket_metni, minimum, maksimum, varsayilan, degisince=None, parent=None):
        super().__init__(parent)

        duzen = QHBoxLayout(self)
        duzen.setContentsMargins(0, 0, 0, 0)
        duzen.setSpacing(10)

        # sol tarafta ne parametresi oldugunu gosteren yazi
        self.etiket = QLabel(etiket_metni)
        self.etiket.setFixedWidth(90)
        self.etiket.setStyleSheet(f"font-size: 12px; color: {IKINCIL_YAZI};")
        duzen.addWidget(self.etiket)

        # ortada slider
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(minimum, maksimum)
        self.slider.setValue(varsayilan)
        self.slider.setStyleSheet(f"""
            QSlider::groove:horizontal {{
                height: 4px;
                background: {YUKSELTI_ARKAPLAN};
                border-radius: 2px;
            }}
            QSlider::handle:horizontal {{
                background: {MOR_VURGU};
                width: 14px; height: 14px;
                margin: -5px 0;
                border-radius: 7px;
            }}
            QSlider::handle:horizontal:hover {{
                background: {MOR_HOVER};
            }}
            QSlider::sub-page:horizontal {{
                background: {MOR_VURGU};
                border-radius: 2px;
            }}
        """)
        duzen.addWidget(self.slider, 1)

        # sag tarafta anlik degeri gosteren sayi
        self.deger_etiketi = QLabel(str(varsayilan))
        self.deger_etiketi.setFixedWidth(42)
        self.deger_etiketi.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.deger_etiketi.setStyleSheet(f"""
            font-size: 12px; font-weight: 600;
            color: {MOR_VURGU};
            font-family: 'Consolas', monospace;
        """)
        duzen.addWidget(self.deger_etiketi)

        # slider hareket edince degeri guncelle
        self.slider.valueChanged.connect(self._deger_degisti)

        # disaridan verilen callback fonksiyonu
        if degisince:
            self.slider.valueChanged.connect(lambda: degisince())

    def _deger_degisti(self, yeni_deger):
        self.deger_etiketi.setText(str(yeni_deger))

    def deger(self):
        return self.slider.value()


# ---------- ANA UYGULAMA PENCERESI ----------
class AnaUygulama(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Görüntü İşleme")
        self.setMinimumSize(1300, 780)
        self.resize(1440, 880)

        # kamera ve zamanlayici degiskenleri
        self.kamera = None
        self.zamanlayici = QTimer()
        self.zamanlayici.timeout.connect(self.kare_yakala)

        # goruntu verileri
        self.mevcut_goruntu = None
        self.islenmis_goruntu = None
        self.kamera_acik = False
        self.secili_filtre = "Orijinal"

        # goz kirpma sayaci
        self.kirpma_sayisi = 0
        self.goz_kapali = False
        self.kirpma_baslangic = None
        self.son_kirpma_zamani = None
        self.kapali_kare_sayisi = 0
        self.acik_kare_sayisi = 0
        self.MIN_KAPALI_KARE = 1   # hizli kirpmalari kacirmamak icin 1 kare yeterli
        self.MIN_ACIK_KARE = 3
        self.KIRPMA_SOGUMASUREKSI = 0.10
        self.yuz_kayip_sayisi = 0
        self.MAX_YUZ_KAYIP_KARE = 5
        self.referans_goz_sayisi = 0
        self.kare_sayaci = 0
        self.son_yuz_kutusu = None
        self.YUZ_TARAMA_ARALIGI = 5

        # MediaPipe blink skoru: yuksek deger goz kapali demek.
        self.BLINK_KAPALI_ESIGI = 0.25
        self.BLINK_ACIK_ESIGI = 0.12
        self.son_blink_skoru = 0.0
        self.ear_gecmisi = []

        # MediaPipe Tasks ile dogrudan goz kirpma skoru al.
        self.face_landmarker = None
        self.mediapipe_aktif = False
        self.SOL_KONTUR = [362,382,381,380,374,373,390,249,263,466,388,387,386,385,384,398]
        self.SAG_KONTUR  = [33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246]
        if MEDIAPIPE_VAR and os.path.exists(FACE_LANDMARKER_MODEL):
            try:
                BaseOptions = mp.tasks.BaseOptions
                FaceLandmarker = mp.tasks.vision.FaceLandmarker
                FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
                RunningMode = mp.tasks.vision.RunningMode
                with open(FACE_LANDMARKER_MODEL, "rb") as model_dosyasi:
                    model_verisi = model_dosyasi.read()
                ayarlar = FaceLandmarkerOptions(
                    base_options=BaseOptions(model_asset_buffer=model_verisi),
                    running_mode=RunningMode.IMAGE,
                    num_faces=1,
                    output_face_blendshapes=True,
                )
                self.face_landmarker = FaceLandmarker.create_from_options(ayarlar)
                self.mediapipe_aktif = True
            except Exception:
                self.mediapipe_aktif = False

        # Haar cascade (mediapipe yoksa yedek, her zaman yukle)
        self.yuz_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.goz_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

        # arayuzu kur
        self._stilleri_uygula()
        self._arayuzu_olustur()
        self._menuyu_olustur()

        # durum cubugu
        self.statusBar().showMessage("Hazır")
        self.statusBar().setStyleSheet(f"""
            QStatusBar {{
                background: {KOYU_ARKAPLAN};
                color: {SOLUK_YAZI};
                border-top: 1px solid {INCE_KENAR};
                font-size: 11px;
                padding: 4px 12px;
            }}
        """)

    # uygulamanin genel gorunumunu belirleyen CSS-benzeri stiller
    def _stilleri_uygula(self):
        self.setStyleSheet(f"""
            QMainWindow {{ background: {ANA_ARKAPLAN}; }}
            QWidget {{
                background: transparent;
                color: {ANA_YAZI};
                font-family: 'Segoe UI', sans-serif;
                font-size: 13px;
            }}
            QComboBox {{
                background: {YUKSELTI_ARKAPLAN};
                color: {ANA_YAZI};
                border: 1px solid {NORMAL_KENAR};
                border-radius: 10px;
                padding: 8px 14px;
                font-size: 13px;
                min-height: 22px;
            }}
            QComboBox:hover {{ border-color: {MOR_VURGU}80; }}
            QComboBox:focus {{ border-color: {MOR_VURGU}; }}
            QComboBox::drop-down {{ border: none; width: 28px; }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 5px solid {SOLUK_YAZI};
                margin-right: 8px;
            }}
            QComboBox QAbstractItemView {{
                background: {UCUNCUL_ARKAPLAN};
                color: {ANA_YAZI};
                border: 1px solid {NORMAL_KENAR};
                border-radius: 10px;
                padding: 4px;
                outline: none;
                selection-background-color: {MOR_VURGU}30;
            }}
            QComboBox QAbstractItemView::item {{
                padding: 6px 12px;
                border-radius: 6px;
                min-height: 28px;
            }}
            QCheckBox {{
                color: {IKINCIL_YAZI};
                font-size: 12px;
                spacing: 8px;
            }}
            QCheckBox::indicator {{
                width: 16px; height: 16px;
                border-radius: 5px;
                border: 1.5px solid {NORMAL_KENAR};
                background: {YUKSELTI_ARKAPLAN};
            }}
            QCheckBox::indicator:hover {{ border-color: {MOR_VURGU}; }}
            QCheckBox::indicator:checked {{
                background: {MOR_VURGU};
                border-color: {MOR_VURGU};
            }}
            QScrollArea {{ border: none; }}
            QScrollBar:vertical {{
                background: transparent; width: 6px; margin: 4px 2px;
            }}
            QScrollBar::handle:vertical {{
                background: {NORMAL_KENAR}; border-radius: 3px; min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{ background: {AKTIF_KENAR}; }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
            QMenuBar {{
                background: {KOYU_ARKAPLAN}; color: {IKINCIL_YAZI};
                border: none; padding: 2px 8px; font-size: 12px;
            }}
            QMenuBar::item {{ padding: 6px 12px; border-radius: 6px; }}
            QMenuBar::item:selected {{ background: {YUKSELTI_ARKAPLAN}; color: {ANA_YAZI}; }}
            QMenu {{
                background: {UCUNCUL_ARKAPLAN}; color: {ANA_YAZI};
                border: 1px solid {NORMAL_KENAR}; border-radius: 10px; padding: 6px;
            }}
            QMenu::item {{ padding: 8px 24px 8px 16px; border-radius: 6px; }}
            QMenu::item:selected {{ background: {MOR_VURGU}25; }}
            QMenu::separator {{ height: 1px; background: {INCE_KENAR}; margin: 4px 8px; }}
        """)

    # ust menudeki dosya ve yardim menulerini olustur
    def _menuyu_olustur(self):
        menu_cubugu = self.menuBar()

        dosya = menu_cubugu.addMenu("Dosya")

        ac = QAction("Görüntü Aç", self)
        ac.setShortcut("Ctrl+O")
        ac.triggered.connect(self.dosyadan_yukle)
        dosya.addAction(ac)

        kaydet = QAction("Kaydet", self)
        kaydet.setShortcut("Ctrl+S")
        kaydet.triggered.connect(self.goruntuyu_kaydet)
        dosya.addAction(kaydet)

        dosya.addSeparator()

        cikis = QAction("Çıkış", self)
        cikis.setShortcut("Ctrl+Q")
        cikis.triggered.connect(self.close)
        dosya.addAction(cikis)

        yardim = menu_cubugu.addMenu("Yardım")
        hakkinda = QAction("Hakkında", self)
        hakkinda.triggered.connect(self._hakkinda_goster)
        yardim.addAction(hakkinda)

    # -------- ARAYUZ OLUSTURMA --------
    # tum arayuz elemanlarini yerlestirir
    def _arayuzu_olustur(self):
        merkez = QWidget()
        merkez.setStyleSheet(f"background: {ANA_ARKAPLAN};")
        self.setCentralWidget(merkez)

        ana_duzen = QHBoxLayout(merkez)
        ana_duzen.setSpacing(0)
        ana_duzen.setContentsMargins(0, 0, 0, 0)

        # sol taraftaki kontrol panelini olustur
        sol_panel = self._sol_paneli_olustur()
        ana_duzen.addWidget(sol_panel)

        # sol panel ile icerik arasina ince cizgi
        ayirici = QFrame()
        ayirici.setFixedWidth(1)
        ayirici.setStyleSheet(f"background: {INCE_KENAR};")
        ana_duzen.addWidget(ayirici)

        # sag taraftaki goruntu gosterim alanini olustur
        icerik = self._icerik_alanini_olustur()
        ana_duzen.addWidget(icerik, 1)

    def _bolum_basligi(self, metin):
        """Sol paneldeki bolum basliklarini olusturur (KAYNAK, FILTRE vs.)"""
        etiket = QLabel(metin)
        etiket.setStyleSheet(f"""
            font-size: 11px; font-weight: 700;
            color: {SOLUK_YAZI};
            letter-spacing: 1.5px;
            padding: 4px 0;
        """)
        return etiket

    def _sol_paneli_olustur(self):
        """Butonlar, filtre secimi, parametre slider'lari ve histogram iceren sol panel"""
        panel = QWidget()
        panel.setFixedWidth(310)
        panel.setStyleSheet(f"QWidget {{ background: {IKINCIL_ARKAPLAN}; }}")

        ana = QVBoxLayout(panel)
        ana.setSpacing(6)
        ana.setContentsMargins(16, 16, 16, 16)

        # scroll icinde olacak icerik (cok fazla kontrol olunca kaydirmak icin)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        icerik = QWidget()
        duzen = QVBoxLayout(icerik)
        duzen.setSpacing(10)
        duzen.setContentsMargins(0, 0, 4, 0)
        scroll.setWidget(icerik)

        # -- Kamera ve dosya butonlari --
        duzen.addWidget(self._bolum_basligi("KAYNAK"))

        buton_izgara = QGridLayout()
        buton_izgara.setSpacing(8)

        # baslat butonu: kamerayi acar
        self.btn_baslat = QPushButton("▶  Başlat")
        self.btn_baslat.setFixedHeight(40)
        self.btn_baslat.setCursor(Qt.PointingHandCursor)
        self.btn_baslat.setStyleSheet(buton_stili_olustur(YESIL))
        self.btn_baslat.clicked.connect(self.kamerayi_baslat)
        buton_izgara.addWidget(self.btn_baslat, 0, 0)

        # durdur butonu: kamerayi kapatir
        self.btn_durdur = QPushButton("■  Durdur")
        self.btn_durdur.setFixedHeight(40)
        self.btn_durdur.setCursor(Qt.PointingHandCursor)
        self.btn_durdur.setStyleSheet(buton_stili_olustur(KIRMIZI))
        self.btn_durdur.setEnabled(False)
        self.btn_durdur.clicked.connect(self.kamerayi_durdur)
        buton_izgara.addWidget(self.btn_durdur, 0, 1)

        # dosya ac butonu: bilgisayardan goruntu secer
        self.btn_dosya_ac = QPushButton("◫  Dosya Aç")
        self.btn_dosya_ac.setFixedHeight(40)
        self.btn_dosya_ac.setCursor(Qt.PointingHandCursor)
        self.btn_dosya_ac.setStyleSheet(buton_stili_olustur(MAVI))
        self.btn_dosya_ac.clicked.connect(self.dosyadan_yukle)
        buton_izgara.addWidget(self.btn_dosya_ac, 1, 0)

        # kaydet butonu: islenmis goruntuyu diske yazar
        self.btn_kaydet = QPushButton("◧  Kaydet")
        self.btn_kaydet.setFixedHeight(40)
        self.btn_kaydet.setCursor(Qt.PointingHandCursor)
        self.btn_kaydet.setStyleSheet(buton_stili_olustur(TURUNCU))
        self.btn_kaydet.clicked.connect(self.goruntuyu_kaydet)
        buton_izgara.addWidget(self.btn_kaydet, 1, 1)

        duzen.addLayout(buton_izgara)
        duzen.addSpacing(6)

        # -- Filtre secim listesi --
        duzen.addWidget(self._bolum_basligi("FİLTRE"))

        self.filtre_listesi = QComboBox()

        # filtreleri kategorilere ayirarak ekliyoruz
        filtre_isimleri = [
            "Orijinal",
            "─── Temel ───",
            "Gri Tonlama",
            "Negatif (Ters Çevirme)",
            "─── Bulanıklaştırma ───",
            "Gauss Bulanıklaştırma",
            "─── Kenar Algılama ───",
            "Kenar Algılama (Canny)",
            "─── Geliştirme ───",
            "Keskinleştirme",
            "─── Eşikleme ───",
            "Eşikleme (Threshold)",
            "─── Efektler ───",
            "Karikatür Efekti",
            "Kalem Çizimi (Sketch)",
            "Pikselleştirme"
        ]
        for isim in filtre_isimleri:
            self.filtre_listesi.addItem(isim)
            # kategori basliklarini tiklanamazlastiralim
            if isim.startswith("───"):
                self.filtre_listesi.model().item(self.filtre_listesi.count() - 1).setEnabled(False)

        self.filtre_listesi.currentTextChanged.connect(self._filtre_degisti)
        duzen.addWidget(self.filtre_listesi)
        duzen.addSpacing(6)

        # -- Filtre parametreleri --
        # her filtre icin farkli anlama gelen iki parametre slider'i var
        duzen.addWidget(self._bolum_basligi("PARAMETRELER"))

        self.parametre1 = ParametreKontrol("Parametre 1", 1, 50, 5, degisince=self._filtreyi_tekrar_uygula)
        duzen.addWidget(self.parametre1)

        self.parametre2 = ParametreKontrol("Parametre 2", 0, 255, 100, degisince=self._filtreyi_tekrar_uygula)
        duzen.addWidget(self.parametre2)

        # ince ayirici cizgi
        cizgi = QFrame()
        cizgi.setFixedHeight(1)
        cizgi.setStyleSheet(f"background: {INCE_KENAR};")
        duzen.addSpacing(2)
        duzen.addWidget(cizgi)
        duzen.addSpacing(2)

        # parlaklik ve kontrast her filtrede gecerli
        self.parlaklik = ParametreKontrol("Parlaklık", -100, 100, 0, degisince=self._filtreyi_tekrar_uygula)
        duzen.addWidget(self.parlaklik)

        self.kontrast = ParametreKontrol("Kontrast", 10, 30, 10, degisince=self._filtreyi_tekrar_uygula)
        duzen.addWidget(self.kontrast)

        # gri cevirmek icin checkbox
        self.gri_kutusu = QCheckBox("Gri tonlamaya dönüştür")
        self.gri_kutusu.stateChanged.connect(self._filtreyi_tekrar_uygula)
        duzen.addWidget(self.gri_kutusu)

        # goz algilama ozelligi icin checkbox
        self.goz_algilama_kutusu = QCheckBox("Göz algılama (kırmızı işaret)")
        self.goz_algilama_kutusu.stateChanged.connect(self._filtreyi_tekrar_uygula)
        duzen.addWidget(self.goz_algilama_kutusu)
        duzen.addSpacing(6)

        # -- Goz kirpma sayac tablosu --
        duzen.addWidget(self._bolum_basligi("GÖZ KIRPMA SAYACI"))

        self.sayac_paneli = QFrame()
        self.sayac_paneli.setStyleSheet(f"""
            QFrame {{
                background: {KOYU_ARKAPLAN};
                border: 1px solid {INCE_KENAR};
                border-radius: 12px;
            }}
        """)
        sayac_duzen = QVBoxLayout(self.sayac_paneli)
        sayac_duzen.setContentsMargins(14, 12, 14, 12)
        sayac_duzen.setSpacing(8)

        # buyuk sayi gosterimi
        self.kirpma_sayi_etiketi = QLabel("0")
        self.kirpma_sayi_etiketi.setAlignment(Qt.AlignCenter)
        self.kirpma_sayi_etiketi.setStyleSheet(f"""
            font-size: 42px; font-weight: 800;
            color: {MOR_VURGU};
            font-family: 'Consolas', 'Segoe UI', monospace;
            background: transparent;
            border: none;
        """)
        sayac_duzen.addWidget(self.kirpma_sayi_etiketi)

        # "kez kirpildi" yazisi
        kez_etiketi = QLabel("kez göz kırpıldı")
        kez_etiketi.setAlignment(Qt.AlignCenter)
        kez_etiketi.setStyleSheet(f"""
            font-size: 11px; color: {SOLUK_YAZI};
            background: transparent; border: none;
            margin-top: -4px;
        """)
        sayac_duzen.addWidget(kez_etiketi)

        # ince ayirici
        sayac_cizgi = QFrame()
        sayac_cizgi.setFixedHeight(1)
        sayac_cizgi.setStyleSheet(f"background: {INCE_KENAR}; border: none;")
        sayac_duzen.addWidget(sayac_cizgi)

        # canli algilama durumu (yuz/goz goruluyor mu)
        self.algilama_durum_etiketi = QLabel("⬤ Kamera bekleniyor")
        self.algilama_durum_etiketi.setAlignment(Qt.AlignCenter)
        self.algilama_durum_etiketi.setStyleSheet(f"""
            font-size: 11px; color: {SOLUK_YAZI};
            background: transparent; border: none;
        """)
        sayac_duzen.addWidget(self.algilama_durum_etiketi)

        # detay bilgileri icin grid
        detay_izgara = QGridLayout()
        detay_izgara.setSpacing(4)

        # dakika basina oran
        oran_baslik = QLabel("dk/kırpma")
        oran_baslik.setStyleSheet(f"font-size: 10px; color: {SOLUK_YAZI}; background: transparent; border: none;")
        detay_izgara.addWidget(oran_baslik, 0, 0)
        self.kirpma_oran_etiketi = QLabel("–")
        self.kirpma_oran_etiketi.setStyleSheet(f"""
            font-size: 14px; font-weight: 700;
            color: {YESIL};
            font-family: 'Consolas', monospace;
            background: transparent; border: none;
        """)
        detay_izgara.addWidget(self.kirpma_oran_etiketi, 1, 0)

        # son kirpma
        son_baslik = QLabel("son kırpma")
        son_baslik.setStyleSheet(f"font-size: 10px; color: {SOLUK_YAZI}; background: transparent; border: none;")
        detay_izgara.addWidget(son_baslik, 0, 1)
        self.son_kirpma_etiketi = QLabel("–")
        self.son_kirpma_etiketi.setStyleSheet(f"""
            font-size: 14px; font-weight: 700;
            color: {TURUNCU};
            font-family: 'Consolas', monospace;
            background: transparent; border: none;
        """)
        detay_izgara.addWidget(self.son_kirpma_etiketi, 1, 1)

        # gecen sure
        sure_baslik = QLabel("geçen süre")
        sure_baslik.setStyleSheet(f"font-size: 10px; color: {SOLUK_YAZI}; background: transparent; border: none;")
        detay_izgara.addWidget(sure_baslik, 0, 2)
        self.gecen_sure_etiketi = QLabel("–")
        self.gecen_sure_etiketi.setStyleSheet(f"""
            font-size: 14px; font-weight: 700;
            color: {MAVI};
            font-family: 'Consolas', monospace;
            background: transparent; border: none;
        """)
        detay_izgara.addWidget(self.gecen_sure_etiketi, 1, 2)

        sayac_duzen.addLayout(detay_izgara)

        # sifirla butonu
        self.btn_sayac_sifirla = QPushButton("↺  Sayacı Sıfırla")
        self.btn_sayac_sifirla.setFixedHeight(32)
        self.btn_sayac_sifirla.setCursor(Qt.PointingHandCursor)
        self.btn_sayac_sifirla.setStyleSheet(f"""
            QPushButton {{
                background-color: {YUKSELTI_ARKAPLAN};
                color: {IKINCIL_YAZI};
                border: 1px solid {INCE_KENAR};
                border-radius: 8px;
                font-size: 11px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {UCUNCUL_ARKAPLAN};
                border-color: {MOR_VURGU}80;
                color: {ANA_YAZI};
            }}
        """)
        self.btn_sayac_sifirla.clicked.connect(self._sayaci_sifirla)
        sayac_duzen.addWidget(self.btn_sayac_sifirla)

        duzen.addWidget(self.sayac_paneli)
        duzen.addSpacing(6)

        # -- Histogram grafigi --
        duzen.addWidget(self._bolum_basligi("HİSTOGRAM"))

        self.histogram = HistogramAlani()
        self.histogram.setFixedHeight(140)
        duzen.addWidget(self.histogram)

        duzen.addStretch()

        # en altta goruntu boyutu/kanal bilgisi
        self.bilgi_etiketi = QLabel("–")
        self.bilgi_etiketi.setStyleSheet(f"""
            font-size: 10px; color: {SOLUK_YAZI};
            font-family: 'Consolas', monospace;
            padding: 8px;
            background: {KOYU_ARKAPLAN};
            border: 1px solid {INCE_KENAR};
            border-radius: 8px;
        """)
        self.bilgi_etiketi.setAlignment(Qt.AlignCenter)
        duzen.addWidget(self.bilgi_etiketi)

        ana.addWidget(scroll, 1)
        return panel

    def _icerik_alanini_olustur(self):
        """Orijinal ve islenmis goruntulerin yan yana gosterildigi alan"""
        alan = QWidget()
        alan.setStyleSheet(f"background: {ANA_ARKAPLAN};")
        duzen = QVBoxLayout(alan)
        duzen.setSpacing(12)
        duzen.setContentsMargins(20, 16, 20, 16)

        # iki goruntu panelini yan yana koy
        panel_duzen = QHBoxLayout()
        panel_duzen.setSpacing(14)

        # sol: orijinal goruntu
        sol_kolon = QVBoxLayout()
        sol_kolon.setSpacing(6)
        orijinal_baslik = QLabel("Orijinal")
        orijinal_baslik.setStyleSheet(f"font-size: 12px; font-weight: 600; color: {SOLUK_YAZI};")
        sol_kolon.addWidget(orijinal_baslik)

        self.orijinal_panel = GoruntuPaneli("KAYNAK", "Kamerayı başlatın veya\nbir görüntü yükleyin")
        sol_kolon.addWidget(self.orijinal_panel, 1)
        panel_duzen.addLayout(sol_kolon, 1)

        # arada ok isareti
        ok = QLabel("→")
        ok.setStyleSheet(f"font-size: 22px; color: {SOLUK_YAZI};")
        ok.setAlignment(Qt.AlignCenter)
        ok.setFixedWidth(30)
        panel_duzen.addWidget(ok)

        # sag: islenmis goruntu
        sag_kolon = QVBoxLayout()
        sag_kolon.setSpacing(6)
        islenmis_baslik = QLabel("İşlenmiş")
        islenmis_baslik.setStyleSheet(f"font-size: 12px; font-weight: 600; color: {SOLUK_YAZI};")
        sag_kolon.addWidget(islenmis_baslik)

        self.islenmis_panel = GoruntuPaneli("ÇIKTI", "Bir filtre seçin")
        sag_kolon.addWidget(self.islenmis_panel, 1)
        panel_duzen.addLayout(sag_kolon, 1)

        duzen.addLayout(panel_duzen, 1)

        # en altta secili filtrenin aciklamasi
        self.filtre_aciklama = QLabel("Orijinal görüntü gösteriliyor.")
        self.filtre_aciklama.setWordWrap(True)
        self.filtre_aciklama.setStyleSheet(f"""
            background: {IKINCIL_ARKAPLAN};
            border: 1px solid {INCE_KENAR};
            border-radius: 10px;
            padding: 10px 16px;
            font-size: 12px;
            color: {IKINCIL_YAZI};
        """)
        duzen.addWidget(self.filtre_aciklama)

        return alan


    # ========== KAMERA ISLEMLERI ==========

    def kamerayi_baslat(self):
        """Kamerayi acar ve goruntu almaya baslar"""
        self.kamera = cv2.VideoCapture(0)

        if not self.kamera.isOpened():
            QMessageBox.warning(self, "Hata", "Kamera açılamadı!\nKameranızın bağlı olduğundan emin olun.")
            self.kamera = None
            return

        # kamera cozunurlugunu ayarla
        self.kamera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.kamera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        self.kamera_acik = True
        self.zamanlayici.start(33)  # yaklasik 30 fps

        # buton durumlarini guncelle
        self.btn_baslat.setEnabled(False)
        self.btn_durdur.setEnabled(True)
        self.btn_dosya_ac.setEnabled(False)
        self.algilama_durum_etiketi.setStyleSheet(
            f"font-size:11px; color:{SOLUK_YAZI}; background:transparent; border:none;")
        self.algilama_durum_etiketi.setText("⬤ Yuz araniyor")
        self.statusBar().showMessage("Kamera aktif")

    def kamerayi_durdur(self):
        """Kamerayi kapatir ve kaynaklari serbest birakir"""
        self.kamera_acik = False
        self.zamanlayici.stop()

        if self.kamera:
            self.kamera.release()
            self.kamera = None

        self.btn_baslat.setEnabled(True)
        self.btn_durdur.setEnabled(False)
        self.btn_dosya_ac.setEnabled(True)
        self.algilama_durum_etiketi.setStyleSheet(
            f"font-size:11px; color:{SOLUK_YAZI}; background:transparent; border:none;")
        self.algilama_durum_etiketi.setText("⬤ Kamera bekleniyor")
        self.statusBar().showMessage("Kamera durduruldu")

    def kare_yakala(self):
        """Zamanlayici her tetiklendiginde kameradan bir kare alir ve isler"""
        if not self.kamera or not self.kamera.isOpened():
            return

        basarili, kare = self.kamera.read()
        if not basarili:
            return

        self.mevcut_goruntu = kare

        # goz algilama aciksa orijinal goruntude de gozleri isaretle ve kirpmayi algilasin
        gosterilecek_orijinal = kare.copy()
        if self.goz_algilama_kutusu.isChecked():
            gosterilecek_orijinal = self._gozleri_isaretle(gosterilecek_orijinal, kirpma_algilasin=True)
        self.orijinal_panel.goruntu_ayarla(gosterilecek_orijinal)

        # secili filtreyi uygula
        sonuc = self._filtreyi_uygula(kare)

        self.islenmis_goruntu = sonuc
        self.islenmis_panel.goruntu_ayarla(sonuc)

        # histogram ve bilgiyi guncelle
        self.histogram.histogrami_guncelle(sonuc)
        self._bilgiyi_guncelle(kare)

        # sayac tablosunun gecen sure etiketi her karede guncellensin
        if self.goz_algilama_kutusu.isChecked() and self.kirpma_baslangic:
            self._sayac_tablosunu_guncelle()


    # ========== DOSYA ISLEMLERI ==========

    def dosyadan_yukle(self):
        """Dosya secme diyalogu acar ve secilen goruntuyu yukler"""
        if self.kamera_acik:
            self.kamerayi_durdur()

        dosya_yolu, _ = QFileDialog.getOpenFileName(
            self, "Görüntü Seç", "",
            "Görüntü Dosyaları (*.png *.jpg *.jpeg *.bmp *.tiff *.webp);;Tüm Dosyalar (*)"
        )

        if not dosya_yolu:
            return

        goruntu = cv2.imread(dosya_yolu)
        if goruntu is None:
            QMessageBox.warning(self, "Hata", "Görüntü yüklenemedi!")
            return

        self.mevcut_goruntu = goruntu

        # orijinal goruntuyu gosterirken goz isareti varsa ekle
        gosterilecek = goruntu.copy()
        if self.goz_algilama_kutusu.isChecked():
            gosterilecek = self._gozleri_isaretle(gosterilecek)
        self.orijinal_panel.goruntu_ayarla(gosterilecek)

        sonuc = self._filtreyi_uygula(goruntu)
        if self.goz_algilama_kutusu.isChecked() and len(sonuc.shape) == 3:
            sonuc = self._gozleri_isaretle(sonuc)

        self.islenmis_goruntu = sonuc
        self.islenmis_panel.goruntu_ayarla(sonuc)

        self.histogram.histogrami_guncelle(sonuc)
        self._bilgiyi_guncelle(goruntu)

        # durum cubuğunda dosya adini goster
        dosya_adi = dosya_yolu.replace("/", "\\").split("\\")[-1]
        self.statusBar().showMessage(f"Yüklendi: {dosya_adi}")

    def goruntuyu_kaydet(self):
        """Islenmis goruntuyu diske kaydeder"""
        if self.islenmis_goruntu is None:
            QMessageBox.information(self, "Bilgi", "Kaydedilecek görüntü yok!")
            return

        dosya_yolu, _ = QFileDialog.getSaveFileName(
            self, "Kaydet", "islenmis_goruntu.png",
            "PNG (*.png);;JPEG (*.jpg);;BMP (*.bmp)"
        )

        if dosya_yolu:
            cv2.imwrite(dosya_yolu, self.islenmis_goruntu)
            dosya_adi = dosya_yolu.replace("/", "\\").split("\\")[-1]
            self.statusBar().showMessage(f"Kaydedildi: {dosya_adi}")


    # ========== FILTRE ISLEMLERI ==========

    def _filtre_degisti(self, yeni_filtre):
        """Kullanici farkli bir filtre sectiginde cagirilir"""
        if yeni_filtre.startswith("───"):
            return  # kategori basliklari tiklaninca birsey yapma

        self.secili_filtre = yeni_filtre
        self._aciklamayi_guncelle(yeni_filtre)
        self._filtreyi_tekrar_uygula()

    def _filtreyi_tekrar_uygula(self):
        """Kamera kapali iken mevcut goruntuye filtreyi tekrar uygular"""
        if self.kamera_acik or self.mevcut_goruntu is None:
            return

        # orijinal paneli de guncelle (goz algilama acilip kapanabilir)
        gosterilecek = self.mevcut_goruntu.copy()
        if self.goz_algilama_kutusu.isChecked():
            gosterilecek = self._gozleri_isaretle(gosterilecek)
        self.orijinal_panel.goruntu_ayarla(gosterilecek)

        sonuc = self._filtreyi_uygula(self.mevcut_goruntu)
        if self.goz_algilama_kutusu.isChecked() and len(sonuc.shape) == 3:
            sonuc = self._gozleri_isaretle(sonuc)

        self.islenmis_goruntu = sonuc
        self.islenmis_panel.goruntu_ayarla(sonuc)
        self.histogram.histogrami_guncelle(sonuc)

    def _ear_hesapla(self, noktalar, indeksler, g, h):
        """Eye Aspect Ratio hesapla. Dusuk deger = goz kapali."""
        pts = [(noktalar[i].x * g, noktalar[i].y * h) for i in indeksler]
        # Dikey mesafeler
        A = np.linalg.norm(np.array(pts[1]) - np.array(pts[5]))
        B = np.linalg.norm(np.array(pts[2]) - np.array(pts[4]))
        # Yatay mesafe
        C = np.linalg.norm(np.array(pts[0]) - np.array(pts[3]))
        if C == 0:
            return 0.30
        return (A + B) / (2.0 * C)

    def _algilama_durumu_yaz(self, metin, renk):
        """Durum etiketini tek yerden guncelle."""
        self.algilama_durum_etiketi.setStyleSheet(
            f"font-size:11px; color:{renk}; background:transparent; border:none;")
        self.algilama_durum_etiketi.setText(metin)

    def _en_buyuk_dikdortgeni_sec(self, dikdortgenler):
        """Verilen adaylar icinden alan olarak en buyugunu don."""
        dikdortgenler = list(dikdortgenler)
        if len(dikdortgenler) == 0:
            return None
        return max(dikdortgenler, key=lambda d: d[2] * d[3])

    def _hizli_yuz_bul(self, gri):
        """Yuz taramasini hafif tutmak icin dusuk cozunurlukte ve aralikli ara."""
        self.kare_sayaci += 1
        if self.son_yuz_kutusu is not None and self.kare_sayaci % self.YUZ_TARAMA_ARALIGI != 0:
            return self.son_yuz_kutusu

        kucuk = cv2.resize(gri, (0, 0), fx=0.5, fy=0.5, interpolation=cv2.INTER_LINEAR)
        yuzler = self.yuz_cascade.detectMultiScale(kucuk, 1.2, 4, minSize=(45, 45))
        yuz = self._en_buyuk_dikdortgeni_sec(yuzler)

        if yuz is None:
            self.son_yuz_kutusu = None
            return None

        x, y, w, h = yuz
        self.son_yuz_kutusu = (x * 2, y * 2, w * 2, h * 2)
        return self.son_yuz_kutusu

    def _haar_gozlerini_bul(self, ust_bolge):
        """Tek cascade ile acik goz adaylarini hizli bul."""
        yukseklik, genislik = ust_bolge.shape[:2]
        if yukseklik == 0 or genislik == 0:
            return []

        min_boy = max(10, int(genislik * 0.06))
        adaylar = self.goz_cascade.detectMultiScale(
            ust_bolge,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(min_boy, min_boy),
        )

        filtreli = []
        for (x, y, w, h) in adaylar:
            merkez_x = x + w / 2
            merkez_y = y + h / 2
            oran = w / max(1, h)
            if merkez_y < yukseklik * 0.12 or merkez_y > yukseklik * 0.9:
                continue
            if merkez_x < genislik * 0.08 or merkez_x > genislik * 0.92:
                continue
            if oran < 0.6 or oran > 2.6:
                continue
            filtreli.append((int(x), int(y), int(w), int(h)))

        filtreli.sort(key=lambda d: d[2] * d[3], reverse=True)
        return filtreli[:2]

    def _blendshape_skoru(self, sonuc, ad):
        """MediaPipe blendshape sonucundan istenen skoru al."""
        if not sonuc.face_blendshapes:
            return 0.0
        for kategori in sonuc.face_blendshapes[0]:
            if kategori.category_name == ad:
                return float(kategori.score)
        return 0.0

    def _gozleri_isaretle(self, goruntu, kirpma_algilasin=False):
        """Goruntude gozu isaretle ve kirpma sayacini buna gore guncelle."""
        if goruntu is None:
            return None

        isaretli = goruntu.copy()
        h, g = isaretli.shape[:2]

        if self.mediapipe_aktif:
            rgb = cv2.cvtColor(isaretli, cv2.COLOR_BGR2RGB)
            kucuk_rgb = cv2.resize(rgb, (0, 0), fx=0.5, fy=0.5, interpolation=cv2.INTER_LINEAR)
            mp_goruntu = mp.Image(image_format=mp.ImageFormat.SRGB, data=kucuk_rgb)
            sonuc = self.face_landmarker.detect(mp_goruntu)

            yuz_bulundu = bool(sonuc.face_landmarks)
            blink_skoru = 0.0
            goz_kapali_simdi = False

            if yuz_bulundu:
                sol_skor = self._blendshape_skoru(sonuc, "eyeBlinkLeft")
                sag_skor = self._blendshape_skoru(sonuc, "eyeBlinkRight")
                blink_skoru = (sol_skor + sag_skor) / 2.0
                self.son_blink_skoru = blink_skoru

                if blink_skoru >= self.BLINK_KAPALI_ESIGI:
                    goz_kapali_simdi = True
                elif blink_skoru <= self.BLINK_ACIK_ESIGI:
                    goz_kapali_simdi = False
                else:
                    goz_kapali_simdi = self.goz_kapali

                renk = (0, 0, 255) if goz_kapali_simdi else (0, 180, 255)
                lm = sonuc.face_landmarks[0]
                for idx_listesi in [self.SOL_KONTUR, self.SAG_KONTUR]:
                    pts_ciz = [(int(lm[i].x * g), int(lm[i].y * h)) for i in idx_listesi if i < len(lm)]
                    for j in range(len(pts_ciz)):
                        cv2.line(isaretli, pts_ciz[j], pts_ciz[(j + 1) % len(pts_ciz)], renk, 1)

                cv2.putText(
                    isaretli,
                    f"Blink: {blink_skoru:.2f}",
                    (10, h - 15),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    renk,
                    1,
                )

            if kirpma_algilasin:
                if yuz_bulundu:
                    if goz_kapali_simdi:
                        self._algilama_durumu_yaz(f"Blink kapali: {blink_skoru:.2f}", TURUNCU)
                    else:
                        self._algilama_durumu_yaz(f"Blink acik: {blink_skoru:.2f}", YESIL)
                else:
                    self._algilama_durumu_yaz("Yuz bulunamadi", KIRMIZI)

                self._kirpma_sayacini_guncelle(yuz_bulundu, goz_kapali_simdi)

            return isaretli

        if self.mediapipe_aktif:
            rgb = cv2.cvtColor(isaretli, cv2.COLOR_BGR2RGB)
            sonuc = self.face_mesh.process(rgb)

            yuz_bulundu = False
            goz_kapali_simdi = False
            ear_ort = 0.30

            if sonuc.multi_face_landmarks:
                yuz_bulundu = True
                lm = sonuc.multi_face_landmarks[0].landmark

                ear_sol = self._ear_hesapla(lm, self.SOL_GOZ_IDX, g, h)
                ear_sag = self._ear_hesapla(lm, self.SAG_GOZ_IDX, g, h)
                ear_ort = (ear_sol + ear_sag) / 2.0

                self.ear_gecmisi.append(ear_ort)
                if len(self.ear_gecmisi) > self.EAR_PENCERE:
                    self.ear_gecmisi.pop(0)
                ear_smooth = sum(self.ear_gecmisi) / len(self.ear_gecmisi)
                goz_kapali_simdi = ear_smooth < self.EAR_ESIGI

                renk = (0, 0, 255) if goz_kapali_simdi else (0, 180, 255)
                for idx_listesi in [self.SOL_KONTUR, self.SAG_KONTUR]:
                    pts_ciz = [(int(lm[i].x * g), int(lm[i].y * h)) for i in idx_listesi]
                    for j in range(len(pts_ciz)):
                        cv2.line(isaretli, pts_ciz[j], pts_ciz[(j + 1) % len(pts_ciz)], renk, 1)

                cv2.putText(
                    isaretli,
                    f"EAR: {ear_smooth:.2f}",
                    (10, h - 15),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    renk,
                    1,
                )

            if kirpma_algilasin:
                if yuz_bulundu:
                    if goz_kapali_simdi:
                        self._algilama_durumu_yaz(f"⬤ Goz kapali  EAR:{ear_ort:.2f}", TURUNCU)
                    else:
                        self._algilama_durumu_yaz(f"⬤ Goz acik  EAR:{ear_ort:.2f}", YESIL)
                else:
                    self._algilama_durumu_yaz("⬤ Yuz bulunamadi", KIRMIZI)

                self._kirpma_sayacini_guncelle(yuz_bulundu, goz_kapali_simdi)

            return isaretli

        gri = cv2.cvtColor(isaretli, cv2.COLOR_BGR2GRAY) if len(isaretli.shape) == 3 else isaretli.copy()
        gri = cv2.equalizeHist(gri)
        yuz = self._hizli_yuz_bul(gri)
        yuz_bulundu = yuz is not None
        goz_bulundu = False

        if yuz_bulundu:
            x, y, w, fh = yuz
            x = max(0, min(x, g - 1))
            y = max(0, min(y, h - 1))
            w = max(1, min(w, g - x))
            fh = max(1, min(fh, h - y))
            roi_g = gri[y:y+fh, x:x+w]
            roi_r = isaretli[y:y+fh, x:x+w]
            ust_bas = int(fh * 0.15)
            ust_bit = int(fh * 0.62)
            ust_bolge = roi_g[ust_bas:ust_bit, :]
            gozler = self._haar_gozlerini_bul(ust_bolge)

            if len(gozler) > 0:
                goz_bulundu = True

            for (ex, ey, ew, eh) in gozler:
                cy_gercek = ey + ust_bas
                cx, cy = ex + ew // 2, cy_gercek + eh // 2
                yaricap = int((ew + eh) * 0.25)
                cv2.circle(roi_r, (cx, cy), yaricap, (0, 0, 255), 2)
                cv2.line(roi_r, (cx - 7, cy), (cx + 7, cy), (0, 0, 255), 1)
                cv2.line(roi_r, (cx, cy - 7), (cx, cy + 7), (0, 0, 255), 1)

        if kirpma_algilasin:
            goz_kapali_simdi = yuz_bulundu and not goz_bulundu

            if yuz_bulundu and goz_bulundu:
                self._algilama_durumu_yaz("⬤ Goz acik", YESIL)
            elif yuz_bulundu:
                self._algilama_durumu_yaz("⬤ Goz kapali", TURUNCU)
            else:
                self._algilama_durumu_yaz("⬤ Yuz bulunamadi", KIRMIZI)

            self._kirpma_sayacini_guncelle(yuz_bulundu, goz_kapali_simdi)

        return isaretli

    def _kirpma_sayacini_guncelle(self, yuz_bulundu, goz_kapali_simdi):
        """Kirpma sayacini gunceller. goz_kapali_simdi=True ise goz kapali."""
        if yuz_bulundu:
            self.yuz_kayip_sayisi = 0
            if self.kirpma_baslangic is None:
                self.kirpma_baslangic = time.time()

            if goz_kapali_simdi:
                self.kapali_kare_sayisi += 1
                self.acik_kare_sayisi = 0
                if not self.goz_kapali and self.kapali_kare_sayisi >= self.MIN_KAPALI_KARE:
                    simdi = time.time()
                    gecen = (simdi - self.son_kirpma_zamani) if self.son_kirpma_zamani else 999
                    if gecen >= self.KIRPMA_SOGUMASUREKSI:
                        self.kirpma_sayisi += 1
                        self.son_kirpma_zamani = simdi
                        self._sayac_tablosunu_guncelle()
            else:
                self.acik_kare_sayisi += 1
                self.kapali_kare_sayisi = 0

            self.goz_kapali = goz_kapali_simdi
        else:
            self.yuz_kayip_sayisi += 1
            if self.yuz_kayip_sayisi >= self.MAX_YUZ_KAYIP_KARE:
                self.goz_kapali = False
                self.kapali_kare_sayisi = 0
                self.acik_kare_sayisi = 0
                self.referans_goz_sayisi = 0
                self.ear_gecmisi.clear() if self.mediapipe_aktif else None

    def _filtreyi_uygula(self, goruntu):
        """
        Ana filtre isleme fonksiyonu.
        Once parlaklik/kontrast ayarlarini uygular,
        sonra secili filtreye gore islemi yapar.
        """
        if goruntu is None:
            return None

        img = goruntu.copy()

        # parlaklik ve kontrast her zaman onceden uygulanir
        parlaklik_degeri = self.parlaklik.deger()
        kontrast_degeri = self.kontrast.deger() / 10.0

        if parlaklik_degeri != 0 or kontrast_degeri != 1.0:
            img = cv2.convertScaleAbs(img, alpha=kontrast_degeri, beta=parlaklik_degeri)

        # gri tonlama kutusunu isarelediyse once griye cevir
        if self.gri_kutusu.isChecked() and self.secili_filtre != "Gri Tonlama":
            img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)

        p1 = self.parametre1.deger()
        p2 = self.parametre2.deger()

        try:
            return self._filtre_isle(img, self.secili_filtre, p1, p2)
        except Exception as hata:
            self.statusBar().showMessage(f"Filtre hatası: {hata}")
            return img

    def _filtre_isle(self, img, filtre_adi, p1, p2):
        """Her filtrenin opencv islemlerini yapar"""

        # goruntudeki hicbir seyi degistirme
        if filtre_adi == "Orijinal":
            return img

        # renk bilgisini kaldir, tek kanal yap
        if filtre_adi == "Gri Tonlama":
            return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # gaussian cekirdegi ile yumusatma (gurultu azaltir)
        if filtre_adi == "Gauss Bulanıklaştırma":
            boyut = p1 * 2 + 1  # cekirdek boyutu tek sayi olmali
            return cv2.GaussianBlur(img, (boyut, boyut), 0)

        # medyan, bilateral vb silindi, sadece kalanlar islenecek

        # canny kenar algilama: iki esik degeri ile calisir
        if filtre_adi == "Kenar Algılama (Canny)":
            gri = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
            return cv2.Canny(gri, p1 * 2, max(p1 * 2 + 1, p2))

        # keskinlestirme cekirdegi: detaylari belirginlestirir
        if filtre_adi == "Keskinleştirme":
            cekirdek = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
            return cv2.filter2D(img, -1, cekirdek)

        # piksel degerlerini tersine cevirir
        if filtre_adi == "Negatif (Ters Çevirme)":
            return cv2.bitwise_not(img)

        # esik degerine gore siyah-beyaz yapar
        if filtre_adi == "Eşikleme (Threshold)":
            gri = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
            _, sonuc = cv2.threshold(gri, p2, 255, cv2.THRESH_BINARY)
            return sonuc

        # karikatur gorunumu: bilateral filtre + kenar birlesimi
        if filtre_adi == "Karikatür Efekti":
            gri = cv2.medianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 5)
            kenarlar = cv2.adaptiveThreshold(gri, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 9)
            renkli = cv2.bilateralFilter(img, 9, 300, 300)
            return cv2.bitwise_and(renkli, renkli, mask=kenarlar)

        # kalem cizimi efekti (dodge ve burn teknigi)
        if filtre_adi == "Kalem Çizimi (Sketch)":
            gri = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
            ters = cv2.bitwise_not(gri)
            bulanik = cv2.GaussianBlur(ters, (21, 21), 0)
            return cv2.divide(gri, 255 - bulanik, scale=256)

        # goruntuyu piksellestirir (mozaik efekti)
        if filtre_adi == "Pikselleştirme":
            y, x = img.shape[:2]
            piksel = max(2, p1)
            kucuk = cv2.resize(img, (max(1, x // piksel), max(1, y // piksel)), interpolation=cv2.INTER_LINEAR)
            return cv2.resize(kucuk, (x, y), interpolation=cv2.INTER_NEAREST)

        return img

    def _aciklamayi_guncelle(self, filtre_adi):
        """Alt kisimdaki filtre aciklama metnini gunceller"""
        aciklamalar = {
            "Orijinal": "Orijinal görüntü gösteriliyor.",
            "Gri Tonlama": "Renk bilgisi kaldırılarak tek kanallı görüntü elde edilir.",
            "Gauss Bulanıklaştırma": "Gaussian çekirdeği ile konvolüsyon tabanlı yumuşatma.",
            "Kenar Algılama (Canny)": "Çok aşamalı Canny kenar algılama algoritması.",
            "Keskinleştirme": "Çekirdek ile detayları belirginleştirme.",
            "Negatif (Ters Çevirme)": "Piksel değerleri tersine çevrilir.",
            "Eşikleme (Threshold)": "Eşik değerine göre siyah-beyaz dönüşüm.",
            "Karikatür Efekti": "Bilateral filtre ve kenar algılama birleşimi.",
            "Kalem Çizimi (Sketch)": "Kalem çizimi görünümü.",
            "Pikselleştirme": "Mozaik efekti."
        }
        aciklama = aciklamalar.get(filtre_adi, "")
        self.filtre_aciklama.setText(f"{filtre_adi}: {aciklama}")

    def _bilgiyi_guncelle(self, goruntu):
        """Sol paneldeki goruntu boyutu bilgisini gunceller"""
        if goruntu is None:
            return
        y, x = goruntu.shape[:2]
        kanal = goruntu.shape[2] if len(goruntu.shape) == 3 else 1
        self.bilgi_etiketi.setText(f"{x}×{y}  |  {kanal} kanal  |  {goruntu.dtype}")

    def _sayaci_sifirla(self):
        """Goz kirpma sayacini sifirlar"""
        self.kirpma_sayisi = 0
        self.goz_kapali = False
        self.kirpma_baslangic = None
        self.son_kirpma_zamani = None
        self.kapali_kare_sayisi = 0
        self.acik_kare_sayisi = 0
        self.referans_goz_sayisi = 0
        self._sayac_tablosunu_guncelle()
        self.statusBar().showMessage("Göz kırpma sayacı sıfırlandı")

    def _sayac_tablosunu_guncelle(self):
        """Sayac panelindeki etiketleri gunceller"""
        # ana sayi
        self.kirpma_sayi_etiketi.setText(str(self.kirpma_sayisi))

        # dakika basina oran
        if self.kirpma_baslangic and self.kirpma_sayisi > 0:
            gecen_saniye = time.time() - self.kirpma_baslangic
            gecen_dakika = gecen_saniye / 60.0
            if gecen_dakika > 0:
                oran = self.kirpma_sayisi / gecen_dakika
                self.kirpma_oran_etiketi.setText(f"{oran:.1f}")
            else:
                self.kirpma_oran_etiketi.setText("–")

            # gecen sure
            dakika = int(gecen_saniye // 60)
            saniye = int(gecen_saniye % 60)
            self.gecen_sure_etiketi.setText(f"{dakika:02d}:{saniye:02d}")
        else:
            self.kirpma_oran_etiketi.setText("–")
            self.gecen_sure_etiketi.setText("–")

        # son kirpma zamani
        if self.son_kirpma_zamani:
            gecen = time.time() - self.son_kirpma_zamani
            if gecen < 1:
                self.son_kirpma_etiketi.setText("şimdi")
            elif gecen < 60:
                self.son_kirpma_etiketi.setText(f"{int(gecen)}sn")
            else:
                self.son_kirpma_etiketi.setText(f"{int(gecen//60)}dk")
        else:
            self.son_kirpma_etiketi.setText("–")

    def _hakkinda_goster(self):
        QMessageBox.about(self, "Hakkında",
            "<p>Python, PyQt5, OpenCV, NumPy, Matplotlib</p>"
            "<p style='color:#888'>Geliştirici: Orkun</p>")

    def closeEvent(self, event):
        """Pencere kapatilirken kamerayi duzgünce kapat"""
        self.kamerayi_durdur()
        event.accept()


# ---------- PROGRAMI BASLAT ----------
if __name__ == "__main__":
    uygulama = QApplication(sys.argv)
    uygulama.setStyle("Fusion")

    # koyu tema icin palette ayarlari
    palet = QPalette()
    palet.setColor(QPalette.Window, QColor(ANA_ARKAPLAN))
    palet.setColor(QPalette.WindowText, QColor(ANA_YAZI))
    palet.setColor(QPalette.Base, QColor(KOYU_ARKAPLAN))
    palet.setColor(QPalette.AlternateBase, QColor(IKINCIL_ARKAPLAN))
    palet.setColor(QPalette.ToolTipBase, QColor(UCUNCUL_ARKAPLAN))
    palet.setColor(QPalette.ToolTipText, QColor(ANA_YAZI))
    palet.setColor(QPalette.Text, QColor(ANA_YAZI))
    palet.setColor(QPalette.Button, QColor(YUKSELTI_ARKAPLAN))
    palet.setColor(QPalette.ButtonText, QColor(ANA_YAZI))
    palet.setColor(QPalette.Link, QColor(MOR_VURGU))
    palet.setColor(QPalette.Highlight, QColor(MOR_VURGU))
    palet.setColor(QPalette.HighlightedText, QColor("#ffffff"))
    uygulama.setPalette(palet)

    pencere = AnaUygulama()
    pencere.show()

    sys.exit(uygulama.exec_())
