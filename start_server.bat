@echo off
echo Starting FIREBASE IMAGE LEVELS ANALYZER backend...
echo.
cd /d "%~dp0"
cd packages\analysis-service
echo Current directory: %cd%
echo.
echo Starting backend server on port 8000...
..\..\venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000
pause