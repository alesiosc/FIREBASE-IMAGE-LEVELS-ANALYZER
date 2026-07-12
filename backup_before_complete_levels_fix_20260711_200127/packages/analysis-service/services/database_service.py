import sqlite3
import os
import logging
from typing import List, Dict, Any

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Define the path for the SQLite database file
# It will be created in the root of the analysis-service package
DB_FILE = os.path.join(os.path.dirname(__file__), '..', 'analysis.db')

def get_db_connection():
    """Creates and returns a connection to the SQLite database."""
    logger.debug(f"DEBUG:    Creating database connection to {DB_FILE}")
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    logger.debug("DEBUG:    Database connection created successfully")
    return conn

def init_db():
    """
    Initializes the database and creates the 'levels' table if it doesn't exist.
    This function is safe to call on every application startup.
    """
    logger.info("INFO:     Initializing database...")
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Create the levels table based on the schema from architecture.md
        logger.debug("DEBUG:    Creating levels table if it doesn't exist")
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
        logger.debug("DEBUG:    Creating index for faster queries by date")
        cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_levels_analysis_date ON levels (analysis_date);
        """)
        
        conn.commit()
        conn.close()
        logger.info("INFO:     Database initialized successfully")
    except Exception as e:
        logger.error(f"ERROR:    Failed to initialize database: {e}")
        raise

def save_levels(analysis_date: str, source_image: str, levels: List[Dict[str, Any]]):
    """Saves a list of extracted levels to the database."""
    logger.info(f"INFO:     Saving {len(levels)} levels from {source_image} for date {analysis_date} to the database...")
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        for level in levels:
            logger.debug(f"DEBUG:    Saving level: {level}")
            cursor.execute("""
                INSERT INTO levels (analysis_date, name, ticker, "group", value, source_image)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (analysis_date, level['name'], level['ticker'], level['group'], level['value'], source_image))
        
        conn.commit()
        conn.close()
        logger.info(f"INFO:     Saved {len(levels)} levels from {source_image} for date {analysis_date} to the database.")
    except Exception as e:
        logger.error(f"ERROR:    Failed to save levels to database: {e}")
        raise

def get_levels_by_date(analysis_date: str, level_name: str = None) -> List[Dict[str, Any]]:
    """Fetches all levels from the database for a specific date, with an optional filter by level name."""
    logger.info(f"INFO:     Fetching levels from database for date {analysis_date}...")
    if level_name:
        logger.info(f"INFO:     Filtering by level name: {level_name}")
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM levels WHERE analysis_date = ?"
        params = (analysis_date,)
        
        if level_name:
            query += " AND name = ?"
            params += (level_name,)
            
        cursor.execute(query, params)
        rows = cursor.fetchall()
        levels = [dict(row) for row in rows]
        conn.close()
        logger.info(f"INFO:     Fetched {len(levels)} levels from database for date {analysis_date}")
        return levels
    except Exception as e:
        logger.error(f"ERROR:    Failed to fetch levels from database: {e}")
        return []

def clear_levels_by_date(analysis_date: str):
    """Clears all levels from the database for a specific date."""
    logger.info(f"INFO:     Clearing levels from database for date {analysis_date}...")
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM levels WHERE analysis_date = ?", (analysis_date,))
        rows_deleted = cursor.rowcount
        
        conn.commit()
        conn.close()
        logger.info(f"INFO:     Cleared {rows_deleted} levels from database for date {analysis_date}")
    except Exception as e:
        logger.error(f"ERROR:    Failed to clear levels from database: {e}")
        raise


def update_levels_groups(levels: List[Dict[str, Any]]):
    """Updates the 'group' for a list of levels in the database."""
    logger.info(f"INFO:     Updating grouping for {len(levels)} levels in the database...")
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        for level in levels:
            logger.debug(f"DEBUG:    Updating level group: {level}")
            cursor.execute("""
                UPDATE levels
                SET "group" = ?
                WHERE id = ?
            """, (level['group'], level['id']))
        
        conn.commit()
        conn.close()
        logger.info(f"INFO:     Updated grouping for {len(levels)} levels in the database.")
    except Exception as e:
        logger.error(f"ERROR:    Failed to update levels groups in database: {e}")
        raise
