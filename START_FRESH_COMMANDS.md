# 🚀 START FROM BEGINNING - Complete Commands

## Step 1: Stop All Running Processes
```powershell
# Stop any Python processes
Stop-Process -Name python -Force -ErrorAction SilentlyContinue

# Stop any Node processes
Stop-Process -Name node -Force -ErrorAction SilentlyContinue
```

## Step 2: Clear Database (Fresh Start)
```powershell
# Remove old database files
Remove-Item "D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\packages\analysis-service\*.db" -Force -ErrorAction SilentlyContinue
```

## Step 3: Start Backend Server
```powershell
# Open Terminal 1 (for backend)
cd D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\packages\analysis-service
D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\my_python_3_11_env\Scripts\python.exe -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Wait for this message:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

## Step 4: Start Frontend (New Terminal)
```powershell
# Open Terminal 2 (for frontend)
cd D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\packages\ui-app
npm start
```

**Wait for:**
```
Compiled successfully!
You can now view ui-app in the browser.
  Local:            http://localhost:3000
```

## Step 5: Test the Application

### In Your Browser:
1. Open **`http://localhost:3000`**
2. Click **"Select Images"**
3. **Upload your 10 images:**
   - NQ Blind Spots
   - NQ Gamma
   - ES Blind Spots
   - ES Gamma
   - SPX Blind Spots
   - SPX Gamma
   - QQQ Blind Spots
   - QQQ Gamma
   - SPY Blind Spots
   - SPY Gamma

4. **Wait for processing** (watch backend terminal for logs)

5. **Check Results:**
   - Should see ticker tabs: ALL, ES, NQ, SPX, QQQ, SPY
   - **Expected counts:**
     - ALL: **115 levels**
     - ES: **23 levels**
     - NQ: **23 levels**
     - SPX: **23 levels**
     - QQQ: **23 levels**
     - SPY: **23 levels**

## Step 6: Monitor Backend Logs

**In the backend terminal, you should see:**
```
INFO:     Mean pixel value: XX
INFO:     🔄 Dark background detected - inverting image
INFO:     Scaling up image 4x for better text detection...
INFO:     PERFORMING 2-COLUMN TABLE OCR
INFO:     Total levels extracted: 10 (or 13)
INFO:     LEVELS PER TICKER:
INFO:       ES: 23 levels
INFO:       NQ: 23 levels
...
INFO:     EXPECTED: 115 TOTAL
INFO:     ACTUAL: 115 TOTAL
INFO:     MISSING: 0 levels
```

## Troubleshooting

### Backend won't start:
```powershell
# Check if port 8000 is in use
Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue

# If something is using it, kill it
Stop-Process -Id <PID> -Force
```

### Frontend won't start:
```powershell
# Check if port 3000 is in use
Get-NetTCPConnection -LocalPort 3000 -ErrorAction SilentlyContinue

# Clear npm cache if needed
npm cache clean --force
```

### Can't see backend logs:
- Make sure you're running backend in a visible terminal (not background)
- Logs show OCR processing details and level counts

## Success Indicators ✅

- ✅ Backend shows "Dark background detected - inverting image"
- ✅ Backend shows "Total levels extracted: 10" or "13" per image
- ✅ Backend shows "ACTUAL: 115 TOTAL, MISSING: 0 levels"
- ✅ Frontend shows ALL (115)
- ✅ Each ticker shows 23 levels
- ✅ No missing GEX labels

## If It Still Doesn't Work

Share with me:
1. What the backend terminal shows
2. What the ticker tab counts are
3. Any errors in browser console (F12)
