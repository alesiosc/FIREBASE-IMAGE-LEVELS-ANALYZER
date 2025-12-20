@echo off
echo Starting FIREBASE IMAGE LEVELS ANALYZER backend...
echo.
cd /d D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\packages\analysis-service
echo Current directory: %cd%
echo.
echo Starting backend server on port 8000...
D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\my_python_3_11_env\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000
pause