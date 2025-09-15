import pytest
import os
import sqlite3
from services.database_service import init_db, get_db_connection, save_levels, get_levels_by_date, update_levels_groups

@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    """Fixture to create a temporary database file for tests."""
    db_path = tmp_path / "test.db"
    monkeypatch.setattr("services.database_service.DB_FILE", str(db_path))
    init_db()
    return str(db_path)

def test_init_db_creates_table(temp_db):
    """
    Tests if the init_db function correctly creates the 'levels' table.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='levels';")
    table = cursor.fetchone()

    conn.close()

    assert table is not None, "The 'levels' table was not created."
    assert table['name'] == 'levels'

def test_init_db_creates_index(temp_db):
    """
    Tests if the init_db function correctly creates the index on the 'levels' table.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM sqlite_master WHERE type='index' AND name='idx_levels_analysis_date';")
    index = cursor.fetchone()

    conn.close()

    assert index is not None, "The 'idx_levels_analysis_date' index was not created."
    assert index['name'] == 'idx_levels_analysis_date'

def test_save_and_get_levels(temp_db):
    """Tests if levels are saved and retrieved correctly."""
    analysis_date = "2025-09-03"
    source_image = "test_image.png"
    levels_to_save = [
        {'name': 'T1', 'ticker': 'SPY', 'group': 'Group A', 'value': 450.0},
        {'name': 'T2', 'ticker': 'AAPL', 'group': 'Group B', 'value': 170.0}
    ]

    save_levels(analysis_date, source_image, levels_to_save)

    retrieved_levels = get_levels_by_date(analysis_date)

    assert len(retrieved_levels) == 2
    assert retrieved_levels[0]['name'] == 'T1'
    assert retrieved_levels[1]['value'] == 170.0

def test_update_levels_groups(temp_db):
    """Tests if the group of levels can be updated correctly."""
    analysis_date = "2025-09-04"
    source_image = "test_image_2.png"
    levels_to_save = [
        {'name': 'T3', 'ticker': 'GOOG', 'group': 'Group C', 'value': 2800.0}
    ]
    save_levels(analysis_date, source_image, levels_to_save)
    retrieved_levels = get_levels_by_date(analysis_date)
    level_id = retrieved_levels[0]['id']

    levels_to_update = [
        {'id': level_id, 'group': 'Group D'}
    ]
    update_levels_groups(levels_to_update)

    updated_levels = get_levels_by_date(analysis_date)
    assert updated_levels[0]['group'] == 'Group D'
