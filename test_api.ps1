# Test Firebase Image Levels Analyzer API Connectivity
# Save this as test_api.ps1 and run with PowerShell

Write-Host "Firebase Image Levels Analyzer - API Test" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Green

try {
    # Test server health endpoint
    $response = Invoke-WebRequest -Uri "http://127.0.0.1:8000/health" -Method GET
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ Server is running and healthy" -ForegroundColor Green
        Write-Host "Response: $($response.Content)" -ForegroundColor Cyan
    } else {
        Write-Host "❌ Server returned status code: $($response.StatusCode)" -ForegroundColor Red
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
Write-Host "Test completed!" -ForegroundColor Green