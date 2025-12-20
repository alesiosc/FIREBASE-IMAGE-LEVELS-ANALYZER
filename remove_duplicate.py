#!/usr/bin/env python3
"""
Script to remove the duplicate file upload section from App.js
"""

def main():
    file_path = r"D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\packages\ui-app\src\App.js"
    
    # Read the current file
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Define the section to remove (the duplicate file upload section at the top)
    # Find the content between the header and the three-column layout
    start_marker = "        {/* File Upload Section */}\n        <div className=\"file-upload-section\">"
    end_marker = "        </div>\n        \n        \n        <div className=\"three-column-layout\">"
    
    # Split the content to remove the duplicate section
    parts = content.split(start_marker)
    if len(parts) > 1:
        # Take everything before the duplicate section and everything after it
        before_section = parts[0]
        after_section = parts[1].split(end_marker, 1)[1]
        
        # Reconstruct the file without the duplicate section
        new_content = before_section + "        \n        \n        <div className=\"three-column-layout\">" + after_section
        
        # Write back to the file
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        print("Duplicate file upload section removed successfully!")
    else:
        print("Section to remove was not found in the file")

if __name__ == "__main__":
    main()
