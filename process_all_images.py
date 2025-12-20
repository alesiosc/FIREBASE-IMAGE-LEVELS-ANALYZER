#!/usr/bin/env python3
\"\"\"
Firebase Image Levels Analyzer - Multi-Image Processing Script

This script processes all 10 test images, extracts levels, and allows 
interactive selection of levels to exclude from grouping/analysis.
\"\"\"

import requests
import json
import time
import os
from datetime import datetime
from pathlib import Path

# Configuration
BASE_URL = \"http://127.0.0.1:8000\"
TEST_DATE = datetime.now().strftime(\"%Y-%m-%d\")

def get_all_test_images():
    \"\"\"Get all test image files from the test_images directory\"\"\"
    test_images_dir = \"D:\\\\MyPythonProjects_2\\\\FIREBASE_IMAGE_LEVELS_ANALYZER\\\\packages\\\\analysis-service\\\\test_images\"
    
    if not os.path.exists(test_images_dir):
        print(f\"Test images directory not found: {test_images_dir}\")
        return []
    
    # Get all PNG files in the directory
    image_files = list(Path(test_images_dir).glob(\"*.png\"))
    return [str(image_file) for image_file in image_files]

def upload_all_images(image_paths, date=None):
    \"\"\"Upload all images to the analysis service\"\"\"
    if date is None:
        date = TEST_DATE
        
    url = f\"{BASE_URL}/api/upload\"
    
    # Prepare files for upload
    files = []
    for image_path in image_paths:
        if os.path.exists(image_path):
            filename = os.path.basename(image_path)
            files.append(('files', (filename, open(image_path, 'rb'), 'image/png')))
            print(f\"Preparing to upload: {filename}\")
        else:
            print(f\"Warning: Image file {image_path} not found\")
    
    if not files:
        print(\"No valid image files to upload\")
        return None
    
    try:
        print(f\"\\nUploading {len(files)} images...\")
        response = requests.post(url, files=files, data={'date': date})
        response.raise_for_status()
        result = response.json()
        print(f\"Upload successful: {result['message']}\")
        print(f\"Levels extracted: {result['levels_extracted']}\")
        return result
    except requests.exceptions.RequestException as e:
        print(f\"Upload failed: {e}\")
        return None
    finally:
        # Close all file handles
        for _, file_tuple in files:
            if hasattr(file_tuple[1], 'close'):
                file_tuple[1].close()

def get_levels_for_date(date=None):
    \"\"\"Get extracted levels for a specific date\"\"\"
    if date is None:
        date = TEST_DATE
        
    url = f\"{BASE_URL}/api/levels/{date}\"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        levels = response.json()
        print(f\"\\nRetrieved {len(levels)} levels for date {date}\")
        return levels
    except requests.exceptions.RequestException as e:
        print(f\"Failed to get levels: {e}\")
        return []

def display_levels_by_group(levels):
    \"\"\"Display levels organized by group\"\"\"
    if not levels:
        print(\"No levels to display\")
        return {}
    
    # Group levels by their group field
    grouped_levels = {}
    for level in levels:
        group = level.get('group', 'Unknown')
        if group not in grouped_levels:
            grouped_levels[group] = []
        grouped_levels[group].append(level)
    
    print(f\"\\nLevels organized by group:\")
    print(\"=\" * 80)
    
    for group, group_levels in grouped_levels.items():
        print(f\"\\nGroup: {group} ({len(group_levels)} levels)\")
        print(\"-\" * 40)
        print(f\"{'ID':<5} {'Ticker':<8} {'Name':<20} {'Value':<12}\")
        print(\"-\" * 40)
        for level in group_levels:
            level_id = level.get('id', 'N/A')
            ticker = level.get('ticker', 'N/A')
            name = level.get('name', 'N/A')
            value = level.get('value', 'N/A')
            print(f\"{level_id:<5} {ticker:<8} {name:<20} {value:<12}\")
    
    return grouped_levels

def interactive_level_exclusion(levels):
    \"\"\"Allow user to interactively select levels to exclude\"\"\"
    if not levels:
        return []
    
    print(f\"\\nInteractive Level Exclusion:\")
    print(\"=\" * 50)
    print(\"You can exclude specific levels from grouping/analysis:\")
    print(\"1. Enter individual level IDs to exclude (comma-separated)\")
    print(\"2. Enter 'group:' followed by group name to exclude entire groups\")
    print(\"3. Press Enter to include all levels\")
    print(\"Example: '1,3,5' or 'group:OCR Detected' or '1,3,group:NQ Levels'\")
    
    # Display levels
    grouped_levels = display_levels_by_group(levels)
    
    user_input = input(\"\\nEnter exclusions or press Enter to include all: \").strip()
    
    if not user_input:
        print(\"Including all levels in analysis\")
        return []
    
    exclusions = []
    group_exclusions = []
    
    # Parse user input
    items = [item.strip() for item in user_input.split(',')]

    for item in items:
        if item.startswith('group:'):
            group_name = item[6:]  # Remove 'group:' prefix
            group_exclusions.append(group_name)
            print(f\"Will exclude entire group: {group_name}\")
        else:
            try:
                level_id = int(item)
                exclusions.append(level_id)
                print(f\"Will exclude level ID: {level_id}\")
            except ValueError:
                print(f\"Warning: Skipping invalid input '{item}'\")
    
    # Add all levels from excluded groups to exclusions
    for level in levels:
        group = level.get('group', 'Unknown')
        if group in group_exclusions:
            exclusions.append(level.get('id', 0))
    
    # Remove duplicates
    exclusions = list(set(exclusions))
    
    if exclusions:
        print(f\"\\nExcluding {len(exclusions)} levels: {exclusions}\")
    else:
        print(\"Including all levels in analysis\")
    
    return exclusions

def trigger_grouping(date=None):
    \"\"\"Trigger grouping for levels on a specific date\"\"\"
    if date is None:
        date = TEST_DATE
        
    url = f\"{BASE_URL}/api/grouping/{date}\"
    
    try:
        print(\"\\nTriggering grouping...\")
        response = requests.post(url)
        response.raise_for_status()
        result = response.json()
        print(f\"Grouping result: {result['message']}\")
        return result
    except requests.exceptions.RequestException as e:
        print(f\"Grouping failed: {e}\")
        return None

def run_analysis(date=None, exclusions=None):
    \"\"\"Run analysis on levels for a specific date with optional exclusions\"\"\"
    if date is None:
        date = TEST_DATE
        
    if exclusions is None:
        exclusions = []
        
    url = f\"{BASE_URL}/api/analyze\"
    
    payload = {
        \"date\": date,
        \"exclusions\": exclusions
    }
    
    try:
        print(\"\\nRunning analysis...\")
        response = requests.post(url, json=payload)
        response.raise_for_status()
        result = response.json()
        print(\"Analysis completed successfully\")
        return result
    except requests.exceptions.RequestException as e:
        print(f\"Analysis failed: {e}\")
        return None

def display_analysis_results(analysis_result):
    \"\"\"Display analysis results in a readable format\"\"\"
    if not analysis_result:
        print(\"No analysis results to display\")
        return
    
    print(f\"\\nAnalysis Results\")
    print(\"=\" * 50)
    
    # Display summary
    if 'summary' in analysis_result:
        print(f\"\\nSummary: {analysis_result['summary']}\")
    
    # Display statistics if available
    if 'statistics' in analysis_result:
        stats = analysis_result['statistics']
        print(f\"\\nStatistics:\")
        if 'overall' in stats:
            overall = stats['overall']
            print(f\"  Total Levels: {overall.get('total_levels', 'N/A')}\")
            print(f\"  Unique Groups: {overall.get('unique_groups', 'N/A')}\")
            
            # Display by group statistics
            if 'by_group' in stats:
                print(f\"\\n  By Group:\")
                for group, group_stats in stats['by_group'].items():
                    print(f\"    {group}: {group_stats.get('count', 'N/A')} levels\")
    
    # Display insights if available
    if 'insights' in analysis_result and analysis_result['insights']:
        print(f\"\\nInsights:\")
        for insight in analysis_result['insights']:
            print(f\"  - {insight}\")
    
    # Display levels if available
    if 'levels' in analysis_result and analysis_result['levels']:
        print(f\"\\nDetailed Levels:\")
        print(\"-\" * 40)
        for level in analysis_result['levels']:
            if isinstance(level, dict):
                name = level.get('name', 'N/A')
                ticker = level.get('ticker', 'N/A')
                value = level.get('value', 'N/A')
                group = level.get('group', 'N/A')
                print(f\"  {ticker} {name}: {value} ({group})\")
            else:
                print(f\"  {level}\")

def main():
    \"\"\"Main function to demonstrate the complete workflow with all 10 images\"\"\"
    print(\"Firebase Image Levels Analyzer - Multi-Image Processing\")
    print(\"=\" * 60)
    
    # Step 1: Get all test images
    print(\"\\nStep 1: Finding test images...\")
    image_paths = get_all_test_images()
    
    if not image_paths:
        print(\"No test images found. Please make sure images exist in the test_images directory\")
        return
    
    print(f\"Found {len(image_paths)} test images\")
    
    # Step 2: Upload all images
    print(\"\\nStep 2: Uploading all images...\")
    upload_result = upload_all_images(image_paths, TEST_DATE)
    
    if not upload_result:
        print(\"Failed to upload images. Exiting.\")
        return
    
    # Wait a moment for processing
    print(\"Waiting for processing to complete...\")
    time.sleep(3)
    
    # Step 3: Get extracted levels
    print(\"\\nStep 3: Retrieving extracted levels...\")
    levels = get_levels_for_date(TEST_DATE)
    
    if not levels:
        print(\"No levels extracted from the images.\")
        return
    
    # Step 4: Interactive level exclusion
    print(\"\\nStep 4: Interactive level exclusion...\")
    exclusions = interactive_level_exclusion(levels)
    
    # Step 5: Trigger grouping
    print(\"\\nStep 5: Triggering grouping...\")
    grouping_result = trigger_grouping(TEST_DATE)
    
    # Wait for grouping to complete
    print(\"Waiting for grouping to complete...\")
    time.sleep(2)
    
    # Step 6: Run analysis with selected exclusions
    print(\"\\nStep 6: Running analysis...\")
    analysis_result = run_analysis(TEST_DATE, exclusions)
    
    # Step 7: Display results
    print(\"\\nStep 7: Displaying results...\")
    display_analysis_results(analysis_result)
    
    print(f\"\\nProcess completed successfully!\")
    print(f\"Test date: {TEST_DATE}\")
    print(f\"Images processed: {len(image_paths)}\")
    print(f\"Levels extracted: {len(levels)}\")
    print(f\"Levels excluded: {len(exclusions)}\")

if __name__ == \"__main__\":
    main()