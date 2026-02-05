
import sqlite3
from typing import Dict, Any, List
from .config import DB_PATH

def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS metrics (
            ts INTEGER PRIMARY KEY,
            cpu_percent REAL NOT NULL,
            mem_percent REAL NOT NULL,
            disk_percent REAL NOT NULL,
            cpu_temp_c REAL,
            net_bytes_in INTEGER NOT NULL,
            net_bytes_out INTEGER NOT NULL
        );
    """)
    conn.commit()
    conn.close()

def insert_metrics(m: Dict[str, Any]) -> None:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT OR REPLACE INTO metrics
        (ts, cpu_percent, mem_percent, disk_percent, cpu_temp_c, net_bytes_in, net_bytes_out)
        VALUES (?, ?, ?, ?, ?, ?, ?);
    """, (
        m["ts"], m["cpu_percent"], m["mem_percent"], m["disk_percent"],
        m["cpu_temp_c"], m["net_bytes_in"], m["net_bytes_out"]
    ))
    conn.commit()
    conn.close()

def fetch_history(minutes: int = 30) -> List[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT *
        FROM metrics
        WHERE ts >= strftime('%s','now') - (? * 60)
        ORDER BY ts ASC;
    """, (minutes,))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def db_ok() -> bool:
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT 1;")
        cur.fetchone()
        conn.close()
        return True
    except Exception:
        return False

def latest_ts() -> int | None:
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT MAX(ts) AS max_ts FROM metrics;")
        row = cur.fetchone()
        conn.close()
        if row and row["max_ts"]:
            return int(row["max_ts"])
        return None
    except Exception:
        return None
