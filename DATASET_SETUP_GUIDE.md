# Dataset Setup Guide (500 Images)

## Recommended Kaggle Datasets

Here are some good options for your requirements:

1. **COCO Dataset** (objects detection - has persons, animals, vehicles)
   - Command: `kaggle datasets download -d awsaf07/coco-2017-dataset`

2. **Open Images Dataset** (can filter for your classes)
   - Command: Download via Kaggle or Google's oidv6 tool

3. **Multi-Class Object Detection**
   - Search: "multi-class object detection 500"

4. **Animals and Vehicles Classification**
   - Search: "animals vehicles classification"

## Steps to Complete

### 1. Install Kaggle CLI
```bash
pip install kaggle
```

### 2. Setup Kaggle API
- Go to: https://www.kaggle.com/settings/account
- Click "Create New API Token"
- This downloads `kaggle.json`
- Place it in: `C:\Users\Asus\.kaggle\kaggle.json`

### 3. Download Dataset
```bash
# Option 1: Download a specific dataset
kaggle datasets download -d <dataset-name>

# Option 2: Examples
kaggle datasets download -d awsaf07/coco-2017-dataset
```

If file is too large, use the web interface at kaggle.com to download manually.

### 4. Extract Downloaded Files
- Extract the ZIP file to: `E:\AI-Image-Recognition-Speech\downloaded_images`
- Create this folder if it doesn't exist

### 5. Run Organization Script
```bash
cd E:\AI-Image-Recognition-Speech
python organize_dataset.py
```

This will:
- Create class folders in `logo/` folder
- Sort images by: person, dog, cat, bird, car, bus, bike, elephant, zebra, bear, other
- Display summary with image counts

## Result Structure
```
logo/
├── person/          (images)
├── dog/             (images)
├── cat/             (images)
├── bird/            (images)
├── car/             (images)
├── bus/             (images)
├── bike/            (images)
├── eagle/           (images)
├── elephant/        (images)
├── zebra/           (images)
└── other/           (images)
```

## Note
The `organize_dataset.py` script uses filenames to classify images. For best results:
- Ensure downloaded images have descriptive filenames
- You may need to manually review and move misclassified images
- Install Pillow if you want image verification: `pip install pillow`

## Manual Alternative
If you can't download from Kaggle:
1. Use Google Images with Bulk Downloader (Fatkun extension)
2. Download ~50-60 images per class (11 classes × 50 = 550)
3. Run the organization script

