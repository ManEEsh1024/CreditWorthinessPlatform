
import os, sqlite3
from typing import Iterable, Dict, Any
from ..config import DB_PATH

os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute('''
    CREATE TABLE IF NOT EXISTS prices (
        ticker TEXT,
        date TEXT,
        close REAL,
        volume REAL,
        PRIMARY KEY (ticker, date)
    );
    ''')
    cur.execute('''
    CREATE TABLE IF NOT EXISTS macro (
        series TEXT,
        date TEXT,
        value REAL,
        PRIMARY KEY (series, date)
    );
    ''')
    cur.execute('''
    CREATE TABLE IF NOT EXISTS news_events (
        ticker TEXT,
        published TEXT,
        title TEXT,
        link TEXT,
        sentiment REAL,
        tags TEXT
    );
    ''')
    cur.execute('''
    CREATE TABLE IF NOT EXISTS features_latest (
        ticker TEXT PRIMARY KEY,
        asof TEXT,
        features_json TEXT
    );
    ''')
    cur.execute('''
    CREATE TABLE IF NOT EXISTS scores (
        ticker TEXT,
        asof TEXT,
        score REAL,
        contributions_json TEXT,
        PRIMARY KEY (ticker, asof)
    );
    ''')
    conn.commit()
    conn.close()

def bulk_insert(table: str, rows: Iterable[Dict[str, Any]]):
    if not rows:
        return
    conn = get_conn()
    cur = conn.cursor()
    keys = list(rows[0].keys())
    placeholders = ",".join("?" for _ in keys)
    sql = f"INSERT OR REPLACE INTO {table} ({','.join(keys)}) VALUES ({placeholders});"
    cur.executemany(sql, ([r[k] for k in keys] for r in rows))
    conn.commit()
    conn.close()
