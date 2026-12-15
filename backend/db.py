"""Ortak SQLite veritabanı bağlantısı (site, CRM ve asistan aynı dosyayı kullanır)."""
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "refresh.db"
SCHEMA_PATH = ROOT / "database" / "schema.sql"


def get_connection():
    """Yabancı anahtar kontrolü açık bir bağlantı döndürür."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """schema.sql varsa uygular (tablolar CREATE TABLE IF NOT EXISTS ile yazılmalı)."""
    if not SCHEMA_PATH.exists():
        return
    conn = get_connection()
    try:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.commit()
    finally:
        conn.close()
