@echo off
echo Firebase Image Levels Analyzer - Complete Workflow
echo ======================================================

cd /d "D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER"

echo Testing API connectivity...
python test_api_connectivity.py

echo.
echo Processing all 10 images...
python process_all_images.py

echo.
echo Workflow completed!
pause