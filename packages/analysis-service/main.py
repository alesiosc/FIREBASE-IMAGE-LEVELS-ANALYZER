import logging
import json
import os
from pathlib import Path
from fastapi import FastAPI, File, UploadFile, Form, Body
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import List, Dict, Any

from services.database_service import init_db, save_levels, get_levels_by_date, update_levels_groups, clear_levels_by_date
from services.image_service import extract_levels_from_image, fix_partial_level_names
from services.grouping_service import group_levels
from services.analysis_service import analyze_levels

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Actions to perform on startup
    print("INFO:     Initializing database...")
    init_db()
    print("INFO:     Database initialized.")
    yield
    # Actions to perform on shutdown
    print("INFO:     Shutting down.")


app = FastAPI(lifespan=lifespan)

# Add CORS middleware - MUST be added BEFORE routes
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3001", "http://127.0.0.1:3001"],  # Allow both localhost and 127.0.0.1 on ports 3000 and 3001
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/api/upload")
async def upload_images(date: str = Form(...), files: List[UploadFile] = File(...)):
    total_levels_extracted = 0
    logger.info(f"INFO:     Starting upload of {len(files)} files for date {date}")
    
    # Clear any existing levels for this date to prevent accumulation
    clear_levels_by_date(date)
    logger.info(f"INFO:     Cleared existing levels for date {date} before processing new files")
    
    for file in files:
        logger.info(f"INFO:     Processing file: {file.filename}")
        image_bytes = await file.read()
        logger.debug(f"DEBUG:    File size: {len(image_bytes)} bytes")
        
        extracted_levels = extract_levels_from_image(image_bytes, file.filename)
        logger.info(f"INFO:     Extracted {len(extracted_levels)} levels from {file.filename}")
        logger.debug(f"DEBUG:    Extracted levels: {extracted_levels}")
        
        if extracted_levels:
            # Ensure each level has the required fields
            validated_levels = []
            for i, level in enumerate(extracted_levels):
                # Apply fix_partial_level_names to ensure proper naming
                fixed_name = fix_partial_level_names(level.get("name", ""))
                
                validated_level = {
                    "name": fixed_name,
                    "ticker": level.get("ticker", "SPY"),
                    "group": level.get("group", level.get("group", "uncategorized")),
                    "value": level.get("value", 0.0)
                }
                validated_levels.append(validated_level)
                logger.debug(f"DEBUG:    Validated level: {validated_level}")
            
            save_levels(date, file.filename, validated_levels)
            total_levels_extracted += len(validated_levels)
            logger.info(f"INFO:     Saved {len(validated_levels)} levels from {file.filename}")

    logger.info(f"INFO:     Upload complete. Processed {len(files)} files, extracted {total_levels_extracted} levels")
    return {"message": f"{len(files)} files processed successfully.", "levels_extracted": total_levels_extracted}

@app.post("/api/grouping/{date}")
def trigger_grouping(date: str):
    levels = get_levels_by_date(date)
    if not levels:
        return {"message": f"No levels found for date {date}"}
    
    grouped_levels = group_levels(levels)
    update_levels_groups(grouped_levels)
    
    return {"message": f"Grouping complete for {len(grouped_levels)} levels for date {date}."}

@app.post("/api/analyze")
def trigger_analysis(body: Dict[str, Any] = Body(...)):
    date = body.get('date')
    excluded_groups = body.get('excluded_groups', [])
    included_groups = body.get('included_groups', [])
    zone_threshold = body.get('zone_threshold', 3.0)  # Default to 3.0 if not provided
    grouping_algorithm = body.get('grouping_algorithm', 'default')  # Default to 'default' if not provided
    
    if not date:
        return {"error": "Date is required"}

    levels = get_levels_by_date(date)
    if not levels:
        return {"message": f"No levels found for date {date}"}
    
    analysis_results = analyze_levels(levels, excluded_groups=excluded_groups, included_groups=included_groups, zone_threshold=zone_threshold, grouping_algorithm=grouping_algorithm)
    
    return analysis_results

@app.get("/api/levels/{date}")
def get_levels(date: str, level_name: str = None):
    levels = get_levels_by_date(date, level_name=level_name)
    return levels

@app.get("/api/test-ocr")
def test_ocr():
    logger.info("INFO:     Test OCR endpoint accessed")
    
    try:
        test_image_path = 'D:\\MyPythonProjects_2\\FIREBASE_IMAGE_LEVELS_ANALYZER\\packages\\analysis-service\\test_images\\2025-10-03_125021.png'
        logger.debug(f"DEBUG:    Reading test image from: {test_image_path}")
        
        with open(test_image_path, 'rb') as f:
            image_bytes = f.read()
        
        logger.debug(f"DEBUG:    Test image size: {len(image_bytes)} bytes")
        levels = extract_levels_from_image(image_bytes)
        logger.info(f"INFO:     Test OCR extracted {len(levels)} levels")
        
        # Show first 3 levels with tickers
        result = []
        for level in levels[:3]:
            result.append({
                "name": level["name"],
                "value": level["value"],
                "ticker": level["ticker"]
            })
        return result
    except Exception as e:
        logger.error(f"ERROR:    Failed to run test OCR: {e}")
        return {"error": f"Failed to run test OCR: {e}"}


# Template storage file path (in project root)
TEMPLATES_FILE = Path(__file__).parent.parent.parent / "search_scenario_templates.json"

def load_templates_from_file() -> Dict[str, Any]:
    """Load templates from JSON file"""
    if TEMPLATES_FILE.exists():
        try:
            with open(TEMPLATES_FILE, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            logger.error(f"Error loading templates: {e}")
            return {}
    return {}

def save_templates_to_file(templates: Dict[str, Any]):
    """Save templates to JSON file"""
    try:
        with open(TEMPLATES_FILE, 'w') as f:
            json.dump(templates, f, indent=2)
        logger.info(f"Templates saved to {TEMPLATES_FILE}")
    except IOError as e:
        logger.error(f"Error saving templates: {e}")
        raise

@app.get("/api/templates")
def get_templates():
    """Get all saved search scenario templates"""
    templates = load_templates_from_file()
    return {"templates": templates}

@app.post("/api/templates")
def save_template(body: Dict[str, Any] = Body(...)):
    """Save a new search scenario template"""
    name = body.get('name')
    scenario = body.get('scenario')
    
    if not name or not scenario:
        return {"error": "Name and scenario are required"}
    
    templates = load_templates_from_file()
    templates[name] = scenario
    save_templates_to_file(templates)
    
    return {"message": f"Template '{name}' saved successfully", "templates": templates}

@app.delete("/api/templates/{name}")
def delete_template(name: str):
    """Delete a search scenario template"""
    templates = load_templates_from_file()
    
    if name not in templates:
        return {"error": f"Template '{name}' not found"}
    
    del templates[name]
    save_templates_to_file(templates)
    
    return {"message": f"Template '{name}' deleted successfully", "templates": templates}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)