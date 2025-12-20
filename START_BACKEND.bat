@echo off
echo Starting Analysis Service Backend...
cd /d "%~dp0\packages\analysis-service"

echo Checking for virtual environment...
if exist "..\..\venv\Scripts\activate.bat" (
    echo Activating existing Python environment...
    call ..\..\venv\Scripts\activate.bat
) else (
    echo Creating new virtual environment...
    python -m venv ..\..\venv
    call ..\..\venv\Scripts\activate.bat
)

echo Installing Python dependencies...
pip install fastapi uvicorn python-multipart python-dotenv
if errorlevel 1 (
    echo Installing from requirements.txt...
    pip install -r requirements.txt
)

echo Starting backend server...
python main.py
pause