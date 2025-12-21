@echo off
echo ============================================
echo   Firebase Image Levels Analyzer
echo   Starting Backend and Frontend...
echo ============================================
echo.

:: Start the Python backend in a new window
echo Starting Python Backend (port 8000)...
start "Backend - Analysis Service" cmd /k "cd /d %~dp0packages\analysis-service && ..\..\my_python_3_11_env\Scripts\python.exe run_server.py"

:: Wait a moment for backend to initialize
timeout /t 3 /nobreak > nul

:: Start the React frontend in a new window
echo Starting React Frontend (port 3000)...
start "Frontend - UI App" cmd /k "cd /d %~dp0packages\ui-app && npm start"

:: Wait for frontend to start then open browser
timeout /t 5 /nobreak > nul
echo.
echo Opening browser...
start http://localhost:3000

echo.
echo ============================================
echo   App is starting!
echo   Backend: http://localhost:8000
echo   Frontend: http://localhost:3000
echo ============================================
echo.
echo Press any key to close this window...
pause > nul
