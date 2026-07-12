@echo off
setlocal
cd /d "%~dp0"

echo ============================================
echo   Starting Backend and Frontend Services
echo ============================================
echo.

REM --------------------------------------------------------
REM  Step 1: Clean up leftover processes & ports
REM --------------------------------------------------------
echo [1/5] Cleaning up previous instances...
taskkill /fi "WINDOWTITLE eq Backend*" /f 2>nul
taskkill /fi "WINDOWTITLE eq Frontend*" /f 2>nul
timeout /t 2 /nobreak >nul

for /f "tokens=5" %%a in ('netstat -aon ^| findstr "LISTENING" ^| findstr ":8000 "') do taskkill /f /pid %%a 2>nul
for /f "tokens=5" %%a in ('netstat -aon ^| findstr "LISTENING" ^| findstr ":3000 "') do taskkill /f /pid %%a 2>nul
timeout /t 2 /nobreak >nul

REM --------------------------------------------------------
REM  Step 2: Verify virtual environment exists
REM --------------------------------------------------------
echo [2/5] Checking Python environment...
if not exist "my_python_3_11_env\Scripts\python.exe" (
    echo ERROR: my_python_3_11_env\Scripts\python.exe not found.
    echo Run: python -m venv my_python_3_11_env
    echo Then: my_python_3_11_env\Scripts\pip install -r requirements.txt
    pause
    exit /b 1
)
echo       Python environment OK.

REM --------------------------------------------------------
REM  Step 3: Start the backend
REM --------------------------------------------------------
echo [3/5] Starting Backend on port 8000...
start "Backend" "my_python_3_11_env\Scripts\python.exe" _start_backend.py

echo       Waiting for backend health check...
set BACKEND_READY=0
for /l %%i in (1,1,60) do (
    curl -s -f http://127.0.0.1:8000/health >nul 2>&1
    if not errorlevel 1 (
        set BACKEND_READY=1
        goto backend_ready
    )
    timeout /t 2 /nobreak >nul
    <nul set /p "=."
)

:backend_ready
echo.
if "%BACKEND_READY%"=="0" (
    echo ERROR: Backend did not become ready at http://127.0.0.1:8000/health
    echo        Check the Backend window for errors.
    pause
    exit /b 1
)
echo       Backend is ready (http://127.0.0.1:8000/health).

REM --------------------------------------------------------
REM  Step 4: Start the frontend
REM --------------------------------------------------------
echo [4/5] Starting Frontend on port 3000...
start "Frontend" /d "%~dp0ui-app" cmd /k "npm start"

echo       Waiting for frontend to be ready...
set FRONTEND_READY=0
for /l %%i in (1,1,90) do (
    curl -s -f http://127.0.0.1:3000 >nul 2>&1
    if not errorlevel 1 (
        set FRONTEND_READY=1
        goto frontend_ready
    )
    timeout /t 2 /nobreak >nul
    <nul set /p "=."
)

:frontend_ready
echo.
if "%FRONTEND_READY%"=="0" (
    echo WARNING: Frontend did not become ready at http://127.0.0.1:3000
    echo         It may still be compiling. Check the Frontend window.
) else (
    echo       Frontend is ready (http://127.0.0.1:3000).
)

REM --------------------------------------------------------
REM  Step 5: Done
REM --------------------------------------------------------
echo.
echo ============================================
echo   Both services launched!
echo.
echo   Backend:   http://127.0.0.1:8000/health
echo   Frontend:  http://localhost:3000
echo ============================================
echo.
echo Close this window when you are done, or leave it
echo open to keep both Backend and Frontend running.
echo.

pause
endlocal
