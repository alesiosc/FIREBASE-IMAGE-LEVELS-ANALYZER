import unittest
import tempfile
import os
import sys
from unittest.mock import patch, MagicMock

# Add the services directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from services.database_service import init_db, save_levels, get_levels_by_date, update_levels_groups

class TestDatabaseService(unittest.TestCase):
    
    def setUp(self):
        """Set up a temporary database file for testing."""
        # Create a temporary database file
        self.temp_db_fd, self.temp_db_path = tempfile.mkstemp(suffix='.db')
        
        # Mock the DB_FILE to use our temporary file
        from services import database_service as db_module
        self.original_db_file = db_module.DB_FILE
        db_module.DB_FILE = self.temp_db_path
    
    def tearDown(self):
        """Clean up the temporary database file."""
        from services import database_service as db_module
        # Restore original DB file path
        db_module.DB_FILE = self.original_db_file
        
        # Close the file descriptor and remove the temporary file
        os.close(self.temp_db_fd)
        if os.path.exists(self.temp_db_path):
            os.remove(self.temp_db_path)
    
    def test_init_db(self):
        """Test database initialization."""
        # This should not raise an exception
        try:
            init_db()
            # Check if the file exists and tables are created
            import sqlite3
            conn = sqlite3.connect(self.temp_db_path)
            cursor = conn.cursor()
            
            # Check if levels table exists
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='levels';")
            tables = cursor.fetchall()
            self.assertTrue(len(tables) > 0)
            
            # Check if index exists
            cursor.execute("SELECT name FROM sqlite_master WHERE type='index' AND name='idx_levels_analysis_date';")
            indexes = cursor.fetchall()
            self.assertTrue(len(indexes) > 0)
            
            conn.close()
        except Exception as e:
            self.fail(f"init_db raised {type(e).__name__} with message: {e}")
    
    def test_save_and_get_levels(self):
        """Test saving and retrieving levels."""
        init_db()  # Initialize the DB
        
        # Define test data
        test_date = "2025-10-04"
        test_image = "test_image.png"
        test_levels = [
            {
                "name": "Level_1",
                "ticker": "NQ",
                "group": "OCR Detected",
                "value": 22274.0
            },
            {
                "name": "Level_2", 
                "ticker": "ES",
                "group": "OCR Detected",
                "value": 4123.5
            }
        ]
        
        # Save levels
        save_levels(test_date, test_image, test_levels)
        
        # Retrieve levels
        retrieved_levels = get_levels_by_date(test_date)
        
        # Verify the data
        self.assertEqual(len(retrieved_levels), 2)
        self.assertEqual(retrieved_levels[0]['analysis_date'], test_date)
        self.assertEqual(retrieved_levels[0]['name'], 'Level_1')
        self.assertEqual(retrieved_levels[0]['ticker'], 'NQ')
        self.assertEqual(retrieved_levels[0]['value'], 22274.0)
        
        self.assertEqual(retrieved_levels[1]['analysis_date'], test_date)
        self.assertEqual(retrieved_levels[1]['name'], 'Level_2')
        self.assertEqual(retrieved_levels[1]['ticker'], 'ES')
        self.assertEqual(retrieved_levels[1]['value'], 4123.5)
        
        # Verify that IDs were assigned (should be integers)
        self.assertIn('id', retrieved_levels[0])
        self.assertIsInstance(retrieved_levels[0]['id'], int)
    
    def test_update_levels_groups(self):
        """Test updating level groups."""
        init_db()  # Initialize the DB
        
        # First save some levels
        test_date = "2025-10-04"
        test_image = "test_image.png"
        test_levels = [
            {
                "name": "Level_1",
                "ticker": "NQ", 
                "group": "OCR Detected",
                "value": 22274.0
            }
        ]
        
        save_levels(test_date, test_image, test_levels)
        
        # Get the level to update, to get its ID
        retrieved_levels = get_levels_by_date(test_date)
        self.assertEqual(len(retrieved_levels), 1)
        level_id = retrieved_levels[0]['id']
        
        # Prepare updated level data
        updated_levels = [
            {
                "id": level_id,
                "group": "Updated Group"
            }
        ]
        
        # Update the group
        update_levels_groups(updated_levels)
        
        # Retrieve again to verify update
        updated_retrieved_levels = get_levels_by_date(test_date)
        self.assertEqual(len(updated_retrieved_levels), 1)
        self.assertEqual(updated_retrieved_levels[0]['group'], "Updated Group")
    
    def test_get_levels_by_date_no_data(self):
        """Test retrieving levels for a date with no data."""
        init_db()  # Initialize the DB
        
        # Try to get levels for a date with no data
        retrieved_levels = get_levels_by_date("2025-01-01")
        
        # Should return an empty list
        self.assertEqual(len(retrieved_levels), 0)
        self.assertIsInstance(retrieved_levels, list)


if __name__ == '__main__':
    unittest.main()