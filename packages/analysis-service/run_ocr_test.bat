@echo off
cd /d "D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\packages\analysis-service"
echo Current directory: %CD%
echo.
echo Running simple OCR test...
echo.

REM Try with system Python 3.11
"C:\Users\Cameron\AppData\Local\Programs\Python\Python311\python.exe" simple_ocr_test.py

echo.
echo Done.
pause