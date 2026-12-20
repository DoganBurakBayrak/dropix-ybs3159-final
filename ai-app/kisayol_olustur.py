"""Windows masaüstüne "REFRESH Asistan" kısayolunu refresh.ico simgesiyle oluşturur.

Çalıştırma (proje kökünden): python ai-app/kisayol_olustur.py
Ek paket gerekmez; kısayolu Windows'un kendi aracı (PowerShell) oluşturur. Yollar çalışırken bulunur.
pythonw önce projenin .venv klasöründe, yoksa bilgisayardaki Python kurulumunda aranır.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr): _s.reconfigure(encoding="utf-8", errors="replace") if hasattr(_s, "reconfigure") else None  # Windows konsolunda Türkçe karakter ve simgeler çökmesin

AI_APP = Path(__file__).resolve().parent
ROOT = AI_APP.parent
LAUNCHER = AI_APP / "src" / "refresh_asistan.pyw"
ICON = AI_APP / "assets" / "refresh.ico"
NAME = "REFRESH Asistan"

# Masaüstü klasörünü Windows'a sorar (OneDrive'a taşınmış masaüstünde de doğru yer)
PS = """
$ErrorActionPreference = 'Stop'
$desktop = [Environment]::GetFolderPath('Desktop')
$link = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $desktop ($env:R_NAME + '.lnk')))
$link.TargetPath = $env:R_TARGET
$link.Arguments = '"' + $env:R_SCRIPT + '"'
$link.WorkingDirectory = $env:R_WORKDIR
$link.IconLocation = $env:R_ICON + ',0'
$link.Description = $env:R_NAME
$link.Save()
"""


def find_pythonw():
    venv = ROOT / ".venv" / "Scripts" / "pythonw.exe"
    if venv.is_file():
        return venv, ".venv"
    near = Path(sys.executable).with_name("pythonw.exe")
    if near.is_file() and ".venv" not in near.parts:
        return near, "bilgisayardaki Python"
    found = shutil.which("pythonw")
    return (Path(found), "bilgisayardaki Python") if found else (None, None)


def main():
    if sys.platform != "win32":
        print("Bu betik yalnızca Windows'ta çalışır.")
        return 1
    if not LAUNCHER.is_file() or not ICON.is_file():
        print("Uygulama dosyaları eksik: ai-app/src/refresh_asistan.pyw ve ai-app/assets/refresh.ico olmalı.")
        return 1
    pythonw, source = find_pythonw()
    if not pythonw:
        print("pythonw bulunamadı. Python 3'ü kurun ya da proje klasöründe 'python -m venv .venv' çalıştırın.")
        return 1
    env = {**os.environ, "R_NAME": NAME, "R_TARGET": str(pythonw), "R_SCRIPT": str(LAUNCHER),
           "R_WORKDIR": str(ROOT), "R_ICON": str(ICON)}
    result = subprocess.run(["powershell", "-NoProfile", "-Command", PS],
                            env=env, capture_output=True)
    if result.returncode != 0:
        print("Kısayol oluşturulamadı; betiği yeniden çalıştırın.")
        return 1
    print(f'Masaüstüne "{NAME}" kısayolu oluşturuldu ({source} kullanılıyor).')
    print("Uygulamayı açmadan önce sunucuyu başlatın: python app.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
