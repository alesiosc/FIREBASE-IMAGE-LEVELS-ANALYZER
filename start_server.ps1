# Start the Firebase Image Levels Analyzer Server
# Save this as start_server.ps1 and run with PowerShell

Write-Host "Starting Firebase Image Levels Analyzer Server..." -ForegroundColor Green
Write-Host "==================================================" -ForegroundColor Green

# Change to the analysis-service directory
Set-Location -Path "packages\analysis-service"

Write-Host "Current directory: $(Get-Location)" -ForegroundColor Yellow
Write-Host "Starting Uvicorn server on port 8000..." -ForegroundColor Yellow
Write-Host "Server will be available at http://127.0.0.1:8000" -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Start the server
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000