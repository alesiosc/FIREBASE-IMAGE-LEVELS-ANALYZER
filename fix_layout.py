with open(r'D:\\MyPythonProjects_2\\FIREBASE_IMAGE_LEVELS_ANALYZER\\packages\\ui-app\\src\\App.js', 'r', encoding='utf-8') as f:
    content = f.read()

# Split the content at the three-column layout to isolate the part we want to modify
parts = content.split('<div className="three-column-layout">')

if len(parts) > 1:
    # The first part contains the duplicate we want to remove
    first_part = parts[0]
    
    # Remove the file-upload-section from the first part
    # We want to keep the h1 but remove the file-upload-section
    if '<div className="file-upload-section">' in first_part:
        # Split at the file-upload-section
        before_upload = first_part.split('<div className="file-upload-section">')[0]
        after_upload = parts[1:]  # Everything after the three-column layout
        
        # Reconstruct without the duplicate upload section
        new_content = before_upload + '<div className="three-column-layout">' + ''.join(after_upload)
        
        with open(r'D:\\MyPythonProjects_2\\FIREBASE_IMAGE_LEVELS_ANALYZER\\packages\\ui-app\\src\\App.js', 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        print('Successfully removed the duplicate file upload section!')
    else:
        print('File upload section not found in the expected location')
else:
    print('Three-column layout not found')