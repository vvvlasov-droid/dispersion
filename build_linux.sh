#!/bin/sh
set -eu
cd "$(dirname "$0")"
export TMPDIR="$PWD/work/tmp"
export XDG_CACHE_HOME="$PWD/work/cache"
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME"
PYTHON="${DISPERSION_PYTHON:-python3}"
"$PYTHON" -m PyInstaller --noconfirm --clean --windowed --onedir --name Dispersion --add-data "$PWD/splash-screen.png:assets" --add-data "$PWD/program-icon.ico:assets" --add-data "$PWD/desktop-icon.png:assets" --add-data "$PWD/taskbar-icon.png:assets" --workpath work/linux-build --specpath work --distpath work/bundle "$PWD/src/main.py"
mkdir -p work/Dispersion.AppDir/usr/bin
cp -a work/bundle/Dispersion/. work/Dispersion.AppDir/usr/bin/
cp desktop-icon.png work/Dispersion.AppDir/dispersion.png
cp packaging/dispersion.desktop work/Dispersion.AppDir/
cp packaging/AppRun work/Dispersion.AppDir/
chmod +x work/Dispersion.AppDir/AppRun
ARCH=x86_64 APPIMAGE_EXTRACT_AND_RUN=1 "$PWD/work/appimagetool.AppImage" --no-appstream work/Dispersion.AppDir work/Dispersion-new.AppImage
mv -f work/Dispersion-new.AppImage dist/Dispersion-x86_64.AppImage
