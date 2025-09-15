import pytest
from fastapi.testclient import TestClient
from main import app
import os
from PIL import Image

client = TestClient(app)

@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    """Fixture to create a temporary database file for tests."""
    db_path = tmp_path / "test.db"
    monkeypatch.setattr("services.database_service.DB_FILE", str(db_path))
    from services.database_service import init_db
    init_db()
    return str(db_path)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_upload_images(temp_db):
    # Create a dummy image file
    img = Image.new('RGB', (10, 10), color = 'red')
    img_path = "test_image.png"
    img.save(img_path)

    with open(img_path, "rb") as f:
        response = client.post("/api/upload", files={"files": f}, data={"date": "2025-09-05"})
    
    os.remove(img_path)

    assert response.status_code == 200
    assert response.json() == {"message": "1 files processed successfully.", "levels_extracted": 1}

def test_get_levels(temp_db):
    from services.database_service import save_levels
    save_levels("2025-09-06", "test.png", [{"name": "T1", "ticker": "SPY", "group": "A", "value": 450.0}])
    response = client.get("/api/levels/2025-09-06")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]['name'] == 'T1'

def test_trigger_grouping(temp_db):
    from services.database_service import save_levels
    save_levels("2025-09-07", "test.png", [{"name": "T1", "ticker": "SPY", "group": "", "value": 450.0}])
    response = client.post("/api/grouping/2025-09-07")
    assert response.status_code == 200
    assert response.json() == {"message": "Grouping complete for 1 levels for date 2025-09-07."}

def test_trigger_analysis(temp_db):
    from services.database_service import save_levels
    save_levels("2025-09-08", "test.png", [{"name": "T1", "ticker": "SPY", "group": "A", "value": 450.0}])
    response = client.post("/api/analyze", json={"date": "2025-09-08"})
    assert response.status_code == 200
    assert response.json()['total_levels'] == 1
