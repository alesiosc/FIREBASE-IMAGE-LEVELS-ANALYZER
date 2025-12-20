@echo off
echo Starting Backend Server...
echo.

REM Change to the analysis service directory
cd /d "D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\packages\analysis-service"

REM Activate the Python virtual environment
call ..\..\my_python_3_11_env\Scripts\activate.bat

REM Check if the virtual environment was activated
if errorlevel 1 (
    echo ERROR: Failed to activate Python virtual environment
    echo Please make sure the virtual environment exists at my_python_3_11_env
    pause
    exit /b 1
)

REM Install required packages if not already installed
echo Installing required packages...
pip install -r ..\..\requirements.txt

REM Start the backend server on port 8000
echo Starting backend server on port 8000...
python run_server.py

pause