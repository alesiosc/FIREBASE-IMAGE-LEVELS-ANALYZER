from fastapi import FastAPI, File, UploadFile, Form, Body
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import List, Dict, Any

from services.database_service import init_db, save_levels, get_levels_by_date, update_levels_groups
from services.image_service import extract_levels_from_image
from services.grouping_service import group_levels
from services.analysis_service import analyze_levels


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Actions to perform on startup
    print("INFO:     Initializing database...")
    init_db()
    print("INFO:     Database initialized.")
    yield
    # Actions to perform on shutdown
    print("INFO:     Shutting down...")


app = FastAPI(lifespan=lifespan)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Allows all origins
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
    for file in files:
        image_bytes = await file.read()
        extracted_levels = extract_levels_from_image(image_bytes)
        if extracted_levels:
            save_levels(date, file.filename, extracted_levels)
            total_levels_extracted += len(extracted_levels)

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
    exclusions = body.get('exclusions', [])
    
    if not date:
        return {"error": "Date is required"}

    levels = get_levels_by_date(date)
    if not levels:
        return {"message": f"No levels found for date {date}"}
    
    analysis_results = analyze_levels(levels, exclusions)
    
    return analysis_results

@app.get("/api/levels/{date}")
def get_levels(date: str):
    levels = get_levels_by_date(date)
    return levels


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
