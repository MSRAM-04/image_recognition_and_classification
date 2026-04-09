from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input, decode_predictions

try:
    mobilenet_model = MobileNetV2(weights="imagenet")
    print("✅ MobileNetV2 loaded successfully")
except Exception as e:
    print(f"❌ Error loading MobileNetV2: {e}")
    mobilenet_model = None
