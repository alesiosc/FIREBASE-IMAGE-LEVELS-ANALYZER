@echo off
echo Testing backend dependencies...

cd /d "D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER"

echo Activating Python environment...
call my_python_3_11_env\Scripts\activate.bat

echo Testing Python imports...
python -c "import pytesseract; print('✓ pytesseract available')"
if errorlevel 1 echo ✗ pytesseract not available

python -c "import cv2; print('✓ OpenCV available')"
if errorlevel 1 echo ✗ OpenCV not available

python -c "import numpy; print('✓ NumPy available')"
if errorlevel 1 echo ✗ NumPy not available

python -c "from PIL import Image; print('✓ PIL available')"
if errorlevel 1 echo ✗ PIL not available

echo.
echo Testing if tesseract executable is accessible...
python -c "import pytesseract; print('Tesseract version:', pytesseract.get_tesseract_version())"
if errorlevel 1 echo Tesseract executable not found or not in PATH

echo.
echo Test complete.
pause