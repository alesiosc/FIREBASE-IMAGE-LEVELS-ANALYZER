@echo off
setlocal
cd /d "D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7) - v2"

set "WEBHOOK=https://discord.com/api/webhooks/1522260327734185984/AqZvYCS4PvhS53XZnqCA0biGaA--np5GRzgs_BBkJuKDKMDKOQ92cdxeaiEH6u2teVUJ"
set "PASTE=C:\Users\Cameron\AppData\Local\Temp\opencode\paste_out.txt"

echo ===========================================================
echo  Make sure SET 2 and SET 4 - BK are filled in:
echo  C:\Users\Cameron\Documents\new 1.txt
echo ===========================================================
pause

echo.
echo STEP 1/4  Capture levels from MQ browser (:9230 /en/levels)
python _fresh_capture.py
if errorlevel 1 (
  echo [!] Capture failed - open MQ on :9230 at /en/levels, then re-run this bat.
  pause
  exit /b 1
)

echo.
echo STEP 2/4  Build SET 1/5/6/7 into new 1.txt (keeps SET 2/4)
python _build_sets.py

echo.
echo STEP 3/4  Assemble paste_out.txt
python _assemble.py

echo.
echo STEP 4/4  Posting levels.txt to Discord (Daily Zones channel)
curl.exe -sS -A "Mozilla/5.0" -F "file=@%PASTE%;type=text/plain;filename=levels.txt" %WEBHOOK%
echo.
echo Done. Check the Daily Zones channel.
pause
