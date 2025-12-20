# ✅ CORRECTED COMMANDS - Run These

## Copy and paste these commands one at a time:

### Step 1: Stop Everything
```
Stop-Process -Name python -Force -ErrorAction SilentlyContinue
```
Then:
```
Stop-Process -Name node -Force -ErrorAction SilentlyContinue
```

### Step 2: Clear Database
```
Remove-Item D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\packages\analysis-service\*.db -Force -ErrorAction SilentlyContinue
```

### Step 3: Start Backend (Keep this terminal open)
```
cd D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\packages\analysis-service
```
Then:
```
D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\my_python_3_11_env\Scripts\python.exe -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```
**Wait for:** INFO: Uvicorn running on http://0.0.0.0:8000

### Step 4: Start Frontend (Open NEW terminal)
```
cd D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\packages\ui-app
```
Then:
```
npm start
```
**Wait for:** Browser opens at http://localhost:3000

### Step 5: Test
1. Upload your 10 images
2. Expected: ALL (115), ES (23), NQ (23), SPX (23), QQQ (23), SPY (23)
