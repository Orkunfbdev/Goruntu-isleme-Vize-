@echo off
echo ===================================================
echo 🖼️  Goruntu Isleme Uygulamasi Baslatiliyor...
echo ===================================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [HATA] Bilgisayarinizda Python kurulu degil veya komut satirindan erisilemiyor.
    echo Lutfen Python'u indirip kurun ve "Add Python to PATH" secenegini isaretlediginizden emin olun.
    pause
    exit /b
)

echo Gerekli kutuphaneler kontrol ediliyor ve yukleniyor...
python -m pip install -r requirements.txt
echo.

echo Uygulama aciliyor, lutfen bekleyin...
python main.py

if errorlevel 1 (
    echo.
    echo [HATA] Beklenmeyen bir problem olustu. Hata kodunu yukaridan inceleyebilirsiniz.
    pause
)
