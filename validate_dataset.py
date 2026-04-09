"""
Enhanced script to validate and reorganize 500-image dataset
"""

import os
import shutil
from pathlib import Path
from collections import Counter

DEST_DIR = r"E:\AI-Image-Recognition-Speech\logo"

# Classes to monitor
CLASSES = ["person", "dog", "cat", "bird", "car", "bus", "bike", "elephant", "zebra", "bear", "eagle", "other"]

def validate_dataset():
    """Validate dataset has ~500 images and is properly organized"""
    
    image_extensions = {'.jpg', '.jpeg', '.png', '.jfif', '.bmp', '.gif', '.tiff'}
    class_counts = {}
    total_images = 0
    
    print("=" * 60)
    print("DATASET VALIDATION REPORT")
    print("=" * 60)
    
    for class_name in CLASSES:
        class_path = os.path.join(DEST_DIR, class_name)
        
        if not os.path.exists(class_path):
            class_counts[class_name] = 0
            continue
        
        # Count images in class folder
        images = [f for f in os.listdir(class_path) 
                 if os.path.isfile(os.path.join(class_path, f)) 
                 and Path(f).suffix.lower() in image_extensions]
        
        count = len(images)
        class_counts[class_name] = count
        total_images += count
        
        # Status indicator
        status = "✓" if count > 0 else "✗"
        print(f"{status} {class_name:15} : {count:3} images")
    
    print("-" * 60)
    print(f"TOTAL IMAGES: {total_images}")
    
    # Check if we have ~500 images
    if 450 <= total_images <= 550:
        print(f"✓ Dataset size is appropriate (target: 500)")
    elif total_images < 450:
        print(f"⚠ Dataset is too small. Need ~{500 - total_images} more images")
    else:
        print(f"⚠ Dataset is too large. Consider removing ~{total_images - 500} images")
    
    print("=" * 60)
    
    return class_counts, total_images

def show_missing_classes(class_counts):
    """Show which classes need more images"""
    avg_per_class = 500 / len(CLASSES)
    print("\nImage Distribution:")
    
    for class_name, count in sorted(class_counts.items(), key=lambda x: x[1]):
        bar_length = int(count / 10)
        bar = "█" * bar_length
        status = "✓" if count > avg_per_class else "⚠"
        print(f"{status} {class_name:15} [{bar:50}] {count}")

if __name__ == "__main__":
    print("\nValidating your dataset...\n")
    class_counts, total = validate_dataset()
    show_missing_classes(class_counts)
    
    print("\n📝 NEXT STEPS:")
    print("1. If images < 500: Download more from Kaggle")
    print("2. Run organize_dataset.py after placing files in 'downloaded_images'")
    print("3. Manually verify and move misclassified images")
    print("4. Once you have 500 images, you're ready for training!")
