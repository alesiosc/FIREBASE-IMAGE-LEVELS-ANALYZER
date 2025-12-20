# Firebase Image Levels Analyzer - Real World Testing Guide

This guide explains how to test the complete workflow with your 10 images.

## Prerequisites

1. Python 3.11+ installed
2. Required Python packages installed (`pip install -r requirements.txt`)
3. Tesseract OCR installed and in PATH (for Windows, download from https://github.com/UB-Mannheim/tesseract/wiki)

## Directory Structure

```
D:\\MyPythonProjects_2\\FIREBASE_IMAGE_LEVELS_ANALYZER\\
├── packages\\
│   ├── analysis-service\\
│   │   ├── main.py          # FastAPI server
│   │   ├── services\\        # Backend services
│   │   └── test_images\\    # Your 10 test images are here
│   └── ui-app\\             # React frontend
└── process_all_images.py    # Script to process all images
```

## How to Test the Real-World Scenario

### Step 1: Start the Backend Server

**Option A: Using PowerShell Script (Recommended)**
```powershell
# In PowerShell, from the project root directory
.\\start_server.ps1
```

**Option B: Manual Command**
```cmd
cd packages\\analysis-service
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The server will start on `http://127.0.0.1:8000`

### Step 2: Test Server Connectivity

**Option A: Using PowerShell Script**
```powershell
# In PowerShell, from the project root directory
.\\test_api.ps1
```

**Option B: Manual Browser Test**
Open your browser and navigate to:
- `http://127.0.0.1:8000/health` - Should return `{"status": "ok"}`
- `http://127.0.0.1:8000/` - Should return `{"Hello": "World"}`

### Step 3: Process All 10 Images

#### Option 1: Automated Script (Recommended)
```powershell
# In PowerShell, from the project root directory
.\\process_images.ps1
```

This will:
1. Upload all 10 images from `test_images` directory
2. Extract levels using OCR with intelligent ticker detection
3. Allow you to interactively select levels to exclude
4. Run grouping and analysis
5. Display results

#### Option 2: Manual UI Process
1. Start the React frontend:
   ```cmd
   cd packages\\ui-app
   npm start
   ```
   
2. Open your browser at `http://localhost:3000`
3. Select today's date
4. Use the UI to:
   - Upload images (select all 10 images)
   - View extracted levels in the Advanced Level Filter
   - Search and exclude specific levels or entire groups
   - Click "Run Analysis"
   - View results

### Step 4: Interactive Level Selection

During processing, you'll be prompted to select levels to exclude:

```
Interactive Level Exclusion:
==================================================
You can exclude specific levels from grouping/analysis:
1. Enter individual level IDs to exclude (comma-separated)
2. Enter 'group:' followed by group name to exclude entire groups
3. Press Enter to include all levels
Example: '1,3,5' or 'group:OCR Detected' or '1,3,group:NQ Levels'
```

### Understanding the Ticker Detection Logic

The system automatically identifies tickers based on number format:
- **5-digit numbers** before decimal → **NQ** (E-mini Nasdaq)
- **4-digit numbers** before decimal → **ES** (E-mini S&P 500)  
- **All other numbers** → **SPY** (default)

## Expected Results

After processing all 10 images, you should see:

1. **Extracted Levels**: All price levels detected in the images
2. **Automatic Grouping**: Similar levels grouped together
3. **Ticker Assignment**: NQ for 5-digit numbers, ES for 4-digit numbers
4. **Statistical Analysis**: Summary statistics and insights
5. **Visual Results**: Enhanced UI display with analysis results

## Troubleshooting

### Common Issues

1. **Server won't start**:
   - Check if port 8000 is already in use
   - Ensure all Python dependencies are installed
   - Verify Tesseract OCR is properly installed

2. **No levels extracted**:
   - Check image quality
   - Ensure images contain recognizable price levels
   - Verify Tesseract OCR installation

3. **Frontend won't connect**:
   - Ensure backend server is running
   - Check if CORS is properly configured

### Useful Commands

```cmd
# Check if server is running
curl http://127.0.0.1:8000/health

# List all test images
dir packages\\analysis-service\\test_images

# Run backend tests
cd packages\\analysis-service
python -m pytest tests/ -v

# Run frontend tests
cd packages\\ui-app
npm test
```

## Files Created for Testing

- `start_server.ps1` - PowerShell script to start the server
- `test_api.ps1` - PowerShell script to test API connectivity
- `process_images.ps1` - PowerShell script to process all images
- `process_all_images.py` - Python script for automated workflow
- `simple_server_test.py` - Simple connectivity test

## Ready for Testing

The system is now ready for real-world testing with your 10 images. The complete workflow includes:

1. Multi-image upload processing
2. OCR-based level extraction with intelligent ticker detection
3. Interactive level selection and exclusion
4. Automatic grouping of similar levels
5. Statistical analysis and insights
6. Enhanced UI visualization of results

Enjoy testing the Firebase Image Levels Analyzer!