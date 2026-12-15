@echo off
cd /d "%~dp0"
set TEMP=%CD%\work\tmp
set TMP=%TEMP%
if not exist work\tmp mkdir work\tmp
py -3.12 -m venv work\windows-env
call work\windows-env\Scripts\activate.bat
python -m pip install -r requirements.txt
if errorlevel 1 exit /b 1
python -m PyInstaller --noconfirm --clean --windowed --onedir --name Dispersion --icon program-icon.ico --add-data "%CD%\splash-screen.png;assets" --add-data "%CD%\program-icon.ico;assets" --add-data "%CD%\desktop-icon.png;assets" --add-data "%CD%\taskbar-icon.png;assets" --workpath work\windows-build --specpath work --distpath dist\windows "%CD%\src\main.py"
if errorlevel 1 exit /b 1
copy README.md dist\windows\Dispersion\README.md
powershell -NoProfile -Command "Compress-Archive -Path 'dist\windows\Dispersion' -DestinationPath 'dist\Dispersion-Windows-Portable.zip' -Force"
echo Portable archive: dist\Dispersion-Windows-Portable.zip
