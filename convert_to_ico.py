from PIL import Image

# Source and destination paths
source_path = r"C:\Users\Cameron\.gemini\antigravity\brain\b3312ab8-e5f4-4dbf-9873-9c761faf918c\firebase_levels_logo_v2_1767297746087.png"
dest_path = r"d:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7)\firebase_levels.ico"

# Open and convert to RGBA (required for ICO format)
img = Image.open(source_path)
img = img.convert('RGBA')

# Resize to 256x256 using high-quality resampling
img = img.resize((256, 256), Image.LANCZOS)

# Save as ICO with proper bitmap format
img.save(dest_path, format='ICO', sizes=[(256, 256)])

print(f"Successfully saved ICO to: {dest_path}")
print(f"Image mode: {img.mode}, Size: {img.size}")
