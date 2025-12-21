@echo off
echo Starting both Backend and Frontend Services...
echo.

REM Kill any existing processes on port 8000 (backend) and port 3000/3001 (frontend)
echo Stopping any existing processes on required ports...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8000') do taskkill /f /pid %%a 2>nul
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :3000') do taskkill /f /pid %%a 2>nul
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :3001') do taskkill /f /pid %%a 2>nul

REM Wait for processes to be killed
timeout /t 3 /nobreak >nul

REM Start the backend server in a new command window
echo Starting Backend Server on port 8000...
start "Backend Server" cmd /k "cd /d %~dp0\packages\analysis-service && call ..\..\my_python_3_11_env\Scripts\activate.bat && python run_server.py"

REM Wait for the backend to start
echo Waiting for backend to start...
timeout /t 8 /nobreak >nul

REM Start the frontend in a new command window
echo Starting Frontend UI on port 3001...
start "Frontend UI" cmd /k "cd /d %~dp0\packages\ui-app && set PORT=3001 && npm start"

echo.
echo Services started! Check your browser:
echo - Backend: http://127.0.0.1:8000 (should show API documentation)
echo - Frontend: http://localhost:3001 (should show the UI)
echo.
echo If you still get 'Failed to fetch' errors, make sure:
echo 1. The backend server is running (check the backend window for errors)
echo 2. You have installed all dependencies with install_dependencies.bat
echo 3. No other processes are using ports 8000 or 3001

echo Both services started in separate windows.
echo Backend should be available at http://127.0.0.1:8000
echo Frontend should be available at http://localhost:3000 or http://localhost:3001
pause