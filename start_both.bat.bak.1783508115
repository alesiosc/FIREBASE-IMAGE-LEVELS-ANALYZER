@echo off
setlocal

echo Starting both Backend and Frontend Services...
echo.

REM Kill any existing cmd windows from previous runs (by window title)
echo Closing leftover service windows...
taskkill /fi "WINDOWTITLE eq Backend Server*" /f 2>nul
taskkill /fi "WINDOWTITLE eq Frontend UI*" /f 2>nul
timeout /t 1 /nobreak >nul

REM Kill any existing processes on port 8000 (backend) and port 3000/3001 (frontend)
echo Stopping any existing processes on required ports...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr "LISTENING" ^| findstr ":8000 "') do taskkill /f /pid %%a 2>nul
for /f "tokens=5" %%a in ('netstat -aon ^| findstr "LISTENING" ^| findstr ":3000 "') do taskkill /f /pid %%a 2>nul
for /f "tokens=5" %%a in ('netstat -aon ^| findstr "LISTENING" ^| findstr ":3001 "') do taskkill /f /pid %%a 2>nul

timeout /t 3 /nobreak >nul

REM Start the backend server with the known-good venv launcher.
echo Starting Backend Server on port 8000...
start "Backend Server" cmd /k "cd /d %~dp0 && .\venv\Scripts\python.exe _start_backend.py"

REM Wait until the backend health endpoint responds before starting React.
echo Waiting for backend health check...
set BACKEND_READY=0
for /l %%i in (1,1,60) do (
    powershell -NoProfile -ExecutionPolicy Bypass -Command "try { $r = Invoke-WebRequest -UseBasicParsing 'http://127.0.0.1:8000/health' -TimeoutSec 2; if ($r.StatusCode -eq 200) { exit 0 } else { exit 1 } } catch { exit 1 }"
    if not errorlevel 1 (
        set BACKEND_READY=1
        goto backend_ready
    )
    timeout /t 2 /nobreak >nul
)

:backend_ready
if "%BACKEND_READY%"=="0" (
    echo.
    echo ERROR: Backend did not become ready at http://127.0.0.1:8000/health
    echo Check the Backend Server window for Python/import errors.
    pause
    exit /b 1
)

echo Backend is ready.
echo.

REM Start the frontend in a new command window
echo Starting Frontend UI on port 3001...
start "Frontend UI" cmd /k "cd /d %~dp0\packages\ui-app && set PORT=3001&& npm start"

echo.
echo Services started. Check your browser:
echo - Backend health: http://127.0.0.1:8000/health
echo - Frontend UI:     http://localhost:3001
echo.
echo If you still get Failed to fetch errors, check the Backend Server window first.

pause
endlocal
