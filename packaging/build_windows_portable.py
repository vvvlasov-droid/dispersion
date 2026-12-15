"""Assemble Windows x64 embedded distribution from official Python + wheels."""
from pathlib import Path
import zipfile,shutil,json,hashlib
root=Path(__file__).resolve().parents[1];work=root/'work/windows';dest=root/'dist/windows/Dispersion'
dest.mkdir(parents=True,exist_ok=True)
runtime=dest/'runtime';runtime.mkdir(exist_ok=True)
with zipfile.ZipFile(work/'python-embed.zip') as z:z.extractall(runtime)
packages=dest/'packages';packages.mkdir(exist_ok=True)
for wheel in sorted((work/'wheels').glob('*.whl')):
    with zipfile.ZipFile(wheel) as z:z.extractall(packages)
(runtime/'python312._pth').write_text('python312.zip\n.\n../packages\n../app\nimport site\n',encoding='utf-8')
app=dest/'app';app.mkdir(exist_ok=True)
for src in (root/'src').glob('*.py'):shutil.copy2(src,app/src.name)
shutil.copy2(root/'packaging/windows_bootstrap.py',app/'bootstrap.py')
for file in (work/'vc-min').glob('*.dll_amd64'):shutil.copy2(file,runtime/file.name.removesuffix('_amd64'))
shutil.copy2(work/'Dispersion.exe',dest/'Dispersion.exe')
for name in ['splash-screen.png','program-icon.ico','desktop-icon.png','taskbar-icon.png']:shutil.copy2(root/name,dest/name)
for name in ['examples','licenses','tests']:
    shutil.copytree(root/name,dest/name,dirs_exist_ok=True)
shutil.copy2(root/'README.md',dest/'README.md')
(dest/'КАК ЗАПУСТИТЬ.txt').write_text('ДИСПЕРСИЯ — Windows Portable x64\n\n1. Распакуйте весь архив в отдельную папку.\n2. Откройте Dispersion.exe. Установка Python не нужна.\n3. Не перемещайте exe отдельно от других файлов.\n\nТребуется Windows 10/11 x64. Папка должна быть доступна для записи.\nВременные файлы и журнал — work, отчёты по умолчанию — reports.\nВ отчёте отсутствует подпись В.В. Власов · Дисперсия 1.0.\nДля проверки доступны examples/однофакторный.disp.json и examples/двухфакторный.disp.json.\n',encoding='utf-8-sig')
(dest/'Проверить.cmd').write_text('@echo off\r\ncd /d "%~dp0"\r\nset QT_QPA_PLATFORM=offscreen\r\nDispersion.exe --smoke-test\r\necho Exit code: %errorlevel%\r\ntype work\\windows.log\r\npause\r\n',encoding='ascii')
metadata={}
for f in [work/'python-embed.zip',work/'vc_redist.x64.exe',work/'Dispersion.exe']+sorted((work/'wheels').glob('*.whl')):metadata[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
(dest/'build-manifest.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
print('Prepared:',dest)
