"""REFRESH Asistan masaüstü başlatıcısı. .pyw: pythonw ile terminal penceresi açılmadan çalışır.

Önce sunucu açık olmalı: python app.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from refresh_desktop.app import main  # noqa: E402

main()
