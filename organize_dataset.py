"""
Script to organize downloaded images into class-based folders
"""

import os
import shutil
from pathlib import Path

# Define source and destination paths
SOURCE_DIR = r"E:\AI-Image-Recognition-Speech\downloaded_images"  # Change this to your download location
DEST_DIR = r"E:\AI-Image-Recognition-Speech\logo"

# Define class folders to create
CLASSES = {
    "person": ["person", "people", "human"],
    "dog": ["dog", "dogs", "puppy"],
    "cat": ["cat", "cats", "kitten"],
    "bird": ["bird", "birds", "eagle", "parrot"],
    "car": ["car", "cars", "vehicle", "automobile"],
    "bus": ["bus", "buses", "coach"],
    "bike": ["bike", "bicycle", "motorcycle"],
    "elephant": ["elephant"],
    "zebra": ["zebra"],
    "bear": ["bear"],
    "other": []  # Catch-all for unclassified images
}

def create_class_folders():
    """Create class-based folder structure in logo directory"""
    for class_name in CLASSES.keys():
        class_path = os.path.join(DEST_DIR, class_name)
        os.makedirs(class_path, exist_ok=True)
        print(f"✓ Created folder: {class_path}")

def get_class_from_filename(filename):
    """Determine class based on filename"""
    filename_lower = filename.lower()
    
    for class_name, keywords in CLASSES.items():
        for keyword in keywords:
            if keyword in filename_lower:
                return class_name
    
    return "other"

def organize_images(source_dir):
    """Move images to appropriate class folders"""
    if not os.path.exists(source_dir):
        print(f"❌ Source directory not found: {source_dir}")
        return
    
    image_extensions = {'.jpg', '.jpeg', '.png', '.jfif', '.bmp', '.gif', '.tiff'}
    moved_count = 0
    
    for filename in os.listdir(source_dir):
        file_path = os.path.join(source_dir, filename)
        
        # Skip directories
        if os.path.isdir(file_path):
            continue
        
        # Check if file is an image
        if not Path(filename).suffix.lower() in image_extensions:
            continue
        
        # Get class and move file
        class_name = get_class_from_filename(filename)
        dest_path = os.path.join(DEST_DIR, class_name, filename)
        
        try:
            shutil.move(file_path, dest_path)
            moved_count += 1
            print(f"✓ Moved: {filename} → {class_name}/")
        except Exception as e:
            print(f"✗ Error moving {filename}: {e}")
    
    print(f"\n✓ Total images organized: {moved_count}")

def count_images_by_class():
    """Count images in each class folder"""
    print("\n=== Dataset Summary ===")
    total = 0
    for class_name in CLASSES.keys():
        class_path = os.path.join(DEST_DIR, class_name)
        if os.path.exists(class_path):
            count = len([f for f in os.listdir(class_path) 
                        if os.path.isfile(os.path.join(class_path, f))])
            print(f"{class_name}: {count} images")
            total += count
    print(f"Total: {total} images")

if __name__ == "__main__":
    print("Starting dataset organization...\n")
    
    # Step 1: Create class folders
    print("1. Creating class folders...")
    create_class_folders()
    
    # Step 2: Organize images
    print("\n2. Organizing images...")
    organize_images(SOURCE_DIR)
    
    # Step 3: Show summary
    count_images_by_class()
    
    print("\n✓ Dataset organization complete!")
