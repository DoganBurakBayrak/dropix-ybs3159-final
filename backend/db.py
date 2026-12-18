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
        _migrate(conn)
        conn.commit()
    finally:
        conn.close()


# Sonradan eklenen sütunlar: eski veritabanı dosyalarına bir kez eklenir (veri silinmez)
NEW_COLUMNS = {
    "campaigns": [
        ("status", "TEXT NOT NULL DEFAULT 'aktif' CHECK (status IN ('taslak', 'aktif'))"),
        ("sms_text", "TEXT"), ("email_subject", "TEXT"), ("email_text", "TEXT"),
    ],
}


def _migrate(conn):
    for table, columns in NEW_COLUMNS.items():
        have = {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}
        for name, ddl in columns:
            if name not in have:
                conn.execute(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}")
