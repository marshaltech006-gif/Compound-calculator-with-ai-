# db_handler.py
import sqlite3
from datetime import datetime
from typing import List, Tuple, Optional

DB_PATH = "compound.db"

def get_conn():
    return sqlite3.connect(DB_PATH)

def create_table():
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS calculations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            principal REAL NOT NULL,
            rate REAL NOT NULL,
            years REAL NOT NULL,
            n INTEGER NOT NULL,
            contribution REAL DEFAULT 0,
            final_amount REAL NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def insert_calculation(principal: float, rate: float, years: float, n: int, contribution: float, final_amount: float) -> int:
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        INSERT INTO calculations (principal, rate, years, n, contribution, final_amount, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (principal, rate, years, n, contribution, final_amount, datetime.utcnow().isoformat()))
    conn.commit()
    rowid = c.lastrowid
    conn.close()
    return rowid

def fetch_all(limit: int = 200) -> List[Tuple]:
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        SELECT id, principal, rate, years, n, contribution, final_amount, created_at
        FROM calculations
        ORDER BY created_at DESC
        LIMIT ?
    ''', (limit,))
    rows = c.fetchall()
    conn.close()
    return rows

def fetch_by_id(row_id: int) -> Optional[Tuple]:
    conn = get_conn()
    c = conn.cursor()
    c.execute('SELECT * FROM calculations WHERE id = ?', (row_id,))
    row = c.fetchone()
    conn.close()
    return row

def delete_by_id(row_id: int) -> None:
    conn = get_conn()
    c = conn.cursor()
    c.execute('DELETE FROM calculations WHERE id = ?', (row_id,))
    conn.commit()
    conn.close()
