import sqlite3
import os
from typing import List, Dict, Any

# Define the path for the SQLite database file
# It will be created in the root of the analysis-service package
DB_FILE = os.path.join(os.path.dirname(__file__), '..', 'analysis.db')

def get_db_connection():
    """Creates and returns a connection to the SQLite database."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """
    Initializes the database and creates the 'levels' table if it doesn't exist.
    This function is safe to call on every application startup.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create the levels table based on the schema from architecture.md
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS levels (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        analysis_date TEXT NOT NULL,
        name TEXT NOT NULL,
        ticker TEXT NOT NULL,
        "group" TEXT NOT NULL,
        value REAL NOT NULL,
        source_image TEXT NOT NULL
    );
    """)
    
    # Create the index for faster queries by date
    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_levels_analysis_date ON levels (analysis_date);
    """)
    
    conn.commit()
    conn.close()

def save_levels(analysis_date: str, source_image: str, levels: List[Dict[str, Any]]):
    """Saves a list of extracted levels to the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    for level in levels:
        cursor.execute("""
            INSERT INTO levels (analysis_date, name, ticker, "group", value, source_image)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (analysis_date, level['name'], level['ticker'], level['group'], level['value'], source_image))
    
    conn.commit()
    conn.close()
    print(f"INFO:     Saved {len(levels)} levels from {source_image} for date {analysis_date} to the database.")

def get_levels_by_date(analysis_date: str) -> List[Dict[str, Any]]:
    """Fetches all levels from the database for a specific date."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM levels WHERE analysis_date = ?", (analysis_date,))
    levels = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return levels

def update_levels_groups(levels: List[Dict[str, Any]]):
    """Updates the 'group' for a list of levels in the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    for level in levels:
        cursor.execute("""
            UPDATE levels
            SET "group" = ?
            WHERE id = ?
        """, (level['group'], level['id']))
    
    conn.commit()
    conn.close()
    print(f"INFO:     Updated grouping for {len(levels)} levels in the database.")
