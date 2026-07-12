import logging
import os
import sqlite3
from typing import Any, Dict, List, Sequence, Tuple

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

DB_FILE = os.path.join(os.path.dirname(__file__), '..', 'analysis.db')


def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def _columns(conn: sqlite3.Connection) -> set[str]:
    return {row[1] for row in conn.execute('PRAGMA table_info(levels)').fetchall()}


def init_db():
    conn = get_db_connection()
    try:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS levels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                analysis_date TEXT NOT NULL,
                name TEXT NOT NULL,
                ticker TEXT NOT NULL,
                source_ticker TEXT,
                "group" TEXT NOT NULL,
                value REAL NOT NULL,
                source_image TEXT NOT NULL
            )
        ''')
        # Safe migration for an existing database.
        if 'source_ticker' not in _columns(conn):
            conn.execute('ALTER TABLE levels ADD COLUMN source_ticker TEXT')
            conn.execute('UPDATE levels SET source_ticker = ticker WHERE source_ticker IS NULL')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_levels_analysis_date ON levels (analysis_date)')
        conn.commit()
    finally:
        conn.close()


def save_levels(analysis_date: str, source_image: str, levels: List[Dict[str, Any]], conn: sqlite3.Connection | None = None):
    owns_conn = conn is None
    conn = conn or get_db_connection()
    try:
        conn.executemany('''
            INSERT INTO levels (analysis_date, name, ticker, source_ticker, "group", value, source_image)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', [
            (
                analysis_date,
                level['name'],
                level['ticker'],
                level.get('source_ticker') or level['ticker'],
                level.get('group', 'uncategorized'),
                float(level['value']),
                source_image,
            )
            for level in levels
        ])
        if owns_conn:
            conn.commit()
    except Exception:
        if owns_conn:
            conn.rollback()
        raise
    finally:
        if owns_conn:
            conn.close()


def replace_levels_for_date(analysis_date: str, levels_by_image: Sequence[Tuple[str, List[Dict[str, Any]]]]):
    """Atomically replace one complete analysis set.

    The old valid set remains intact if extraction/validation fails before this call,
    or if any database insert fails inside the transaction.
    """
    conn = get_db_connection()
    try:
        conn.execute('BEGIN IMMEDIATE')
        conn.execute('DELETE FROM levels WHERE analysis_date = ?', (analysis_date,))
        for source_image, levels in levels_by_image:
            save_levels(analysis_date, source_image, levels, conn=conn)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_levels_by_date(analysis_date: str, level_name: str = None) -> List[Dict[str, Any]]:
    conn = get_db_connection()
    try:
        query = 'SELECT * FROM levels WHERE analysis_date = ?'
        params: List[Any] = [analysis_date]
        if level_name:
            query += ' AND name = ?'
            params.append(level_name)
        query += ' ORDER BY value, id'
        return [dict(row) for row in conn.execute(query, params).fetchall()]
    finally:
        conn.close()


def clear_levels_by_date(analysis_date: str):
    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM levels WHERE analysis_date = ?', (analysis_date,))
        conn.commit()
    finally:
        conn.close()


def update_levels_groups(levels: List[Dict[str, Any]]):
    conn = get_db_connection()
    try:
        conn.executemany('UPDATE levels SET "group" = ? WHERE id = ?', [
            (level['group'], level['id']) for level in levels
        ])
        conn.commit()
    finally:
        conn.close()
