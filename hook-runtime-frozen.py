# PyInstaller runtime hook: when frozen, use exe directory and copy bundled config if missing.
import os
import sys
import shutil

if getattr(sys, "frozen", False):
    _meipass = getattr(sys, "_MEIPASS", "")
    _exe_dir = os.path.dirname(os.path.abspath(sys.executable))
    os.chdir(_exe_dir)

    _bundled_files = [
        "appid.ini",
        "whois-location-config.ini",
        "iknow-config.ini",
        "run-config.ini",
        "client_secret.json",
    ]
    for name in _bundled_files:
        src = os.path.join(_meipass, name)
        dst = os.path.join(_exe_dir, name)
        if os.path.isfile(src) and not os.path.isfile(dst):
            try:
                shutil.copy2(src, dst)
            except Exception:
                pass
