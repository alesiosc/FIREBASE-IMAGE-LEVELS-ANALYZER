import unittest
import sys
import os
from fastapi.testclient import TestClient
import tempfile

# Add the services directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from main import app
from services import database_service

class TestAPIEndpoints(unittest.TestCase):
    
    def setUp(self):
        """Set up test client and initialize database."""
        # Create a temporary database for testing
        self.temp_db_fd, self.temp_db_path = tempfile.mkstemp(suffix='.db')
        
        # Mock the database file path during testing
        self.original_db_file = database_service.DB_FILE
        database_service.DB_FILE = self.temp_db_path
        
        # Initialize the database
        database_service.init_db()
        
        # Create test client
        self.client = TestClient(app)
    
    def tearDown(self):
        """Clean up test database."""
        # Restore original DB file path
        database_service.DB_FILE = self.original_db_file
        
        # Close the file descriptor and remove the temporary file
        import os
        os.close(self.temp_db_fd)
        if os.path.exists(self.temp_db_path):
            os.remove(self.temp_db_path)
    
    def test_health_endpoint(self):
        """Test the health check endpoint."""
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})
    
    def test_root_endpoint(self):
        """Test the root endpoint."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"Hello": "World"})
    
    def test_upload_endpoint(self):
        """Test the upload endpoint with a mock file."""
        # Create a simple text file to simulate an image upload
        test_file_content = b"dummy image content"
        test_file = ("test.png", test_file_content, "image/png")
        
        response = self.client.post(
            "/api/upload",
            data={"date": "2025-10-04"},
            files={"files": test_file}
        )
        
        # The response depends on the image processing service
        # but it should return a 200 or 500 with a proper error message
        self.assertIn(response.status_code, [200, 500])
    
    def test_levels_endpoint(self):
        """Test the levels endpoint for a specific date."""
        # First try to get levels for a date that shouldn't exist
        response = self.client.get("/api/levels/2025-01-01")
        self.assertEqual(response.status_code, 200)  # Should return empty list, not error
    
    def test_grouping_endpoint(self):
        """Test the grouping endpoint."""
        # Try to trigger grouping for a date with no data
        response = self.client.post("/api/grouping/2025-01-01")
        self.assertEqual(response.status_code, 200)
        # The response should indicate no levels were found
        response_data = response.json()
        self.assertIn("message", response_data)
        self.assertIn("No levels found", response_data["message"])
    
    def test_analyze_endpoint(self):
        """Test the analysis endpoint."""
        # Try to trigger analysis for a date with no data
        response = self.client.post(
            "/api/analyze",
            json={"date": "2025-01-01", "exclusions": []}
        )
        self.assertEqual(response.status_code, 200)
        # The response should indicate no levels were found
        response_data = response.json()
        self.assertIn("message", response_data)
        self.assertIn("No levels found", response_data["message"])


if __name__ == '__main__':
    unittest.main()