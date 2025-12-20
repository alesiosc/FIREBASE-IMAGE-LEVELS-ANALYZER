@app.post("/api/upload")
async def upload_images(date: str = Form(...), files: List[UploadFile] = File(...)):
    total_levels_extracted = 0
    logger.info(f"INFO:     Starting upload of {len(files)} files for date {date}")
    
    for file in files:
        logger.info(f"INFO:     Processing file: {file.filename}")
        image_bytes = await file.read()
        logger.debug(f"DEBUG:    File size: {len(image_bytes)} bytes")
        
        extracted_levels = extract_levels_from_image(image_bytes)
        logger.info(f"INFO:     Extracted {len(extracted_levels)} levels from {file.filename}")
        logger.debug(f"DEBUG:    Extracted levels: {extracted_levels}")
        
        if extracted_levels:
            # Ensure each level has the required fields
            validated_levels = []
            for i, level in enumerate(extracted_levels):
                validated_level = {
                    "name": level.get("name", f"Level_{i+1}"),
                    "ticker": level.get("ticker", "SPY"),
                    "group": level.get("group", "OCR Detected"),
                    "value": level.get("value", 0.0)
                }
                validated_levels.append(validated_level)
                logger.debug(f"DEBUG:    Validated level: {validated_level}")
            
            save_levels(date, file.filename, validated_levels)
            total_levels_extracted += len(validated_levels)
            logger.info(f"INFO:     Saved {len(validated_levels)} levels from {file.filename}")

    logger.info(f"INFO:     Upload complete. Processed {len(files)} files, extracted {total_levels_extracted} levels")
    return {"message": f"{len(files)} files processed successfully.", "levels_extracted": total_levels_extracted}