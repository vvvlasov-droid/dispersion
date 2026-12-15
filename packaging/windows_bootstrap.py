"""Entrypoint for the embedded Windows distribution."""
import os,sys,traceback
from pathlib import Path
root=Path(__file__).resolve().parent.parent
os.environ['DISPERSION_HOME']=str(root)
try:
    (root/'work').mkdir(exist_ok=True)
    # pythonw has no console: retain diagnostics inside the portable folder.
    log=open(root/'work'/'windows.log','a',encoding='utf-8',buffering=1)
    sys.stdout=log;sys.stderr=log
    import ctypes
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('Dispersion.AgriculturalANOVA')
    import main
    main.main()
except SystemExit:
    raise
except BaseException:
    message=traceback.format_exc()
    try:(root/'work'/'startup-error.txt').write_text(message,encoding='utf-8')
    except OSError:pass
    import ctypes
    ctypes.windll.user32.MessageBoxW(0,'Ошибка запуска. Подробности в work\\startup-error.txt.\n'+message[-1400:],'Дисперсия',0x10)
    raise
