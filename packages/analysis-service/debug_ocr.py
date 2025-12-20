from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
import sys
import os
import traceback

# Add parent directory to path to import services
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.image_service import extract_levels_from_image, extract_levels_with_ocr
from services.database_service import DatabaseService
from services.analysis_service import AnalysisService

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Firebase Image Levels Analyzer API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
db_service = DatabaseService()
analysis_service = AnalysisService()

@app.get("/")
async def root():
    return {"message": "Firebase Image Levels Analyzer API"}

@app.post("/api/upload")
async def upload_image(file: UploadFile = File(...)):
    """
    Upload and process a trading chart image to extract price levels.
    """
    try:
        # Read file content
        content = await file.read()
        
        # Extract levels from image
        levels = extract_levels_from_image(content)
        
        # Save to database
        saved_levels = []
        for level in levels:
            saved_level = db_service.save_level(level)
            saved_levels.append(saved_level)
        
        return {
            "message": f"Successfully processed {file.filename}",
            "levels": saved_levels,
            "count": len(saved_levels)
        }
    except Exception as e:
        logger.error(f"Error processing upload: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/levels/{date}")
async def get_levels_by_date(date: str):
    """
    Retrieve all levels for a specific date.
    """
    try:
        levels = db_service.get_levels_by_date(date)
        return {"levels": levels, "count": len(levels)}
    except Exception as e:
        logger.error(f"Error retrieving levels: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/analyze")
async def analyze_levels(request: dict):
    """
    Analyze filtered levels to find confluence zones.
    """
    try:
        exclusions = request.get("exclusions", [])
        level_name = request.get("levelName", "")
        
        # Get all levels (in a real app, you might filter by date)
        all_levels = db_service.get_all_levels()
        
        # Filter out excluded levels
        filtered_levels = [
            level for level in all_levels 
            if str(level.get("id", "")) not in exclusions
        ]
        
        # Perform analysis
        results = analysis_service.analyze_levels(filtered_levels)
        
        return {
            "results": results,
            "input_count": len(all_levels),
            "filtered_count": len(filtered_levels),
            "exclusions": exclusions
        }
    except Exception as e:
        logger.error(f"Error analyzing levels: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/test-ocr")
async def test_ocr(file: UploadFile = File(...)):
    """
    Test OCR extraction on an image without saving to database.
    """
    try:
        # Read file content
        content = await file.read()
        
        # Extract levels using OCR
        levels = extract_levels_with_ocr(content)
        
        return {
            "message": f"OCR test on {file.filename}",
            "levels": levels,
            "count": len(levels)
        }
    except Exception as e:
        logger.error(f"Error in OCR test: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)