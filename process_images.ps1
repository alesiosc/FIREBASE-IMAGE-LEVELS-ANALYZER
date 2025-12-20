# Process All Images Script for Firebase Image Levels Analyzer
# Save this as process_images.ps1 and run with PowerShell

Write-Host "Firebase Image Levels Analyzer - Process All Images" -ForegroundColor Green
Write-Host "====================================================" -ForegroundColor Green

# Test if server is running first
try {
    $healthResponse = Invoke-WebRequest -Uri "http://127.0.0.1:8000/health" -Method GET
    if ($healthResponse.StatusCode -eq 200) {
        Write-Host "✅ Server is running and healthy" -ForegroundColor Green
        
        # Run the Python script to process all images
        Write-Host "Starting image processing workflow..." -ForegroundColor Yellow
        python process_all_images.py
        
    } else {
        Write-Host "❌ Server health check failed with status: $($healthResponse.StatusCode)" -ForegroundColor Red
    }
} catch {
    Write-Host "❌ Cannot connect to server. Make sure the server is running on port 8000" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "To start the server:" -ForegroundColor Yellow
    Write-Host "1. Open PowerShell in the project root directory" -ForegroundColor Yellow
    Write-Host "2. Run: .\start_server.ps1" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Processing completed!" -ForegroundColor Green