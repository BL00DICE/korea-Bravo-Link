@echo off
cd /d "%~dp0"
python -m pip install pyinstaller pywinusb pystray pillow
if errorlevel 1 goto fail
python -m PyInstaller --noconfirm --clean --onefile --windowed --collect-submodules pywinusb --collect-submodules pystray --icon bravo.ico --add-data "bravo.ico;." --add-data "bravo_icon.png;." --name KoreaBravoLink link.py
if errorlevel 1 goto fail
if not exist dist\KoreaBravoLink.exe goto fail
echo SUCCESS: dist\KoreaBravoLink.exe
pause
exit /b 0
:fail
echo BUILD FAILED - copy the error messages for diagnosis.
pause
exit /b 1
