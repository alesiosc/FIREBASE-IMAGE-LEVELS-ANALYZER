@echo off
echo Installing Backend Dependencies...
cd /d "%~dp0"
if exist "my_python_3_11_env\Scripts\activate.bat" (
    call my_python_3_11_env\Scripts\activate.bat
) else (
    py -3.11 -m venv my_python_3_11_env
    call my_python_3_11_env\Scripts\activate.bat
)
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo Installing Frontend Dependencies...
cd /d "%~dp0\ui-app"
if exist "node_modules" (
    echo Node modules already exist, skipping installation...
) else (
    npm install
)

echo.
echo Dependencies installation complete!
pause