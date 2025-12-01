@echo off
REM === ULTIMATE CHARMAP FIX ===
chcp 65001 >nul
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
title MeterRTC_Sync.exe Builder - Charmap FIXED
color 0A

echo 🚀 PyInstaller Build - Charmap Error FIXED
echo.

REM Verify files
if not exist "app.py" (echo ❌ app.py missing! & timeout /t 3 & exit /b 1)
if not exist "templates" (echo ❌ templates/ missing! & timeout /t 3 & exit /b 1)

REM Install packages
echo 📦 Installing...
pip install pyinstaller pillow flask pyserial
pip install --upgrade pyinstaller

REM Convert icon
if exist "clock_icon.png" (
    echo 🔄 PNG → ICO...
    python -c "from PIL import Image; Image.open('clock_icon.png').save('clock_icon.ico')"
)

REM Clean
echo 🧹 Cleaning...
rmdir /s /q build dist 2>nul
del *.spec 2>nul

REM === ULTIMATE BUILD COMMAND ===
echo ⚙️  Building (charmap fixed)...
pyinstaller ^
    --onefile ^
    --windowed ^
    --name=MeterRTC_Sync ^
    --add-data "templates;templates" ^
    --hidden-import=flask ^
    --hidden-import=jinja2 ^
    --hidden-import=werkzeug ^
    --hidden-import=serial ^
    --hidden-import=serial.tools.list_ports ^
    --collect-all=encodings ^
    --collect-all=locale ^
    --exclude-module=matplotlib ^
    --exclude-module=tkinter ^
    %1 ^
    app.py

if %errorlevel% neq 0 (
    echo ❌ Build failed - check app.py encoding fix
    pause
    exit /b 1
)

echo.
echo ✅✅✅ SUCCESS! dist\MeterRTC_Sync.exe ready ✅✅✅
echo 📏 Size: ~60MB - Normal for PyInstaller
echo 🎉 Test: Double-click exe → Flask starts
explorer dist
pause
