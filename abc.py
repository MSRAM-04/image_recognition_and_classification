import zipfile

zip_path = r"E:\archive (2).zip"
output_path = r"E:\extracted_dataset"

with zipfile.ZipFile(zip_path, 'r') as z:
    z.extractall(output_path)
    print("Extraction complete!")