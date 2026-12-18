"""Testlerin ortak kurulumu: geçici veritabanı, sahte Gemini istemcisi, yardımcılar.

Bu modül ilk içe aktarıldığında database/refresh.db yerine şemadan kurulan geçici bir veritabanı kullanılır.
"""
import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import backend.db as db  # noqa: E402

_tmp = tempfile.TemporaryDirectory()
db.DB_PATH = Path(_tmp.name) / "test.db"
db.init_db()

import backend.services.mailer as mailer  # noqa: E402
mailer.notify_studio = lambda *a, **k: None   # testte e-posta gönderilmez

from app import app  # noqa: E402
from backend.api import assistant as assistant_api  # noqa: E402
from refresh_ai import customer, llm  # noqa: E402

SECRET = "GIZLI-ANAHTAR-DENEME-123"


def _day():
    d = date.today() + timedelta(days=2)
    return (d + timedelta(days=1) if d.weekday() == 6 else d).isoformat()


ORDER_ARGS = {"urun_id": 1, "adet": 2, "tarih": _day(), "saat": "11:00", "musteri_tipi": "ogrenci",
              "fikir_notu": "Kulüp logosu", "ad": "Test Kullanıcı", "telefon": "0500 000 00 00",
              "eposta": "test@ornek.test"}


def resp(text=None, calls=None):
    """Gemini yanıtını taklit eder."""
    fcs = [SimpleNamespace(name=n, args=a) for n, a in (calls or [])]
    return SimpleNamespace(text=text, function_calls=fcs or None,
                           candidates=[SimpleNamespace(content="model-turn")])


class FakeModels:
    def __init__(self, script):
        self.script, self.calls, self.configs = list(script), [], []

    def generate_content(self, model, contents, config):
        self.calls.append(contents)
        self.configs.append(config)
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def use_fake(*script):
    fake = SimpleNamespace(models=FakeModels(script))
    llm._client = fake
    return fake.models


def count(sql, *args):
    conn = sqlite3.connect(db.DB_PATH)
    try:
        return conn.execute(sql, args).fetchone()[0]
    finally:
        conn.close()
