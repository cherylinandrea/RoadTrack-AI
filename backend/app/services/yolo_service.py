# backend/app/services/yolo_service.py
import os
import io
import numpy as np
from PIL import Image
from ultralytics import YOLO
from pathlib import Path

# ── EXACT class names from YOUR data.yaml (order matters!) ───────────────
CLASS_NAMES = [
    "alligator cracking",    # 0
    "edge cracking",         # 1
    "longitudinal cracking", # 2
    "patching",              # 3
    "pothole",               # 4
    "rutting",               # 5
    "transverse cracking",   # 6
]

CLASS_LABELS = {
    "alligator cracking":    "Alligator Cracking",
    "edge cracking":         "Edge Cracking",
    "longitudinal cracking": "Longitudinal Cracking",
    "patching":              "Patching",
    "pothole":               "Pothole",
    "rutting":               "Rutting",
    "transverse cracking":   "Transverse Cracking",
}

# ── FIX: Force the correct model path ──
# Get the absolute path to your backend directory
BACKEND_DIR = Path(__file__).parent.parent.parent  # Goes up to backend/
MODEL_PATH = os.getenv("YOLO_MODEL_PATH", "ml/models/yolo11_road.pt")

# If it's a relative path, make it absolute
if not os.path.isabs(MODEL_PATH):
    MODEL_PATH = str(BACKEND_DIR / MODEL_PATH)

print(f"🔍 Looking for model at: {MODEL_PATH}")

# Verify the model exists
if not os.path.exists(MODEL_PATH):
    print(f"❌ ERROR: Model not found at {MODEL_PATH}")
    # Try alternative locations
    alternatives = [
        "backend/ml/models/yolo11_road.pt",
        "ml/models/yolo11_road.pt",
        "../ml/models/yolo11_road.pt",
    ]
    for alt in alternatives:
        full_alt = str(BACKEND_DIR / alt)
        if os.path.exists(full_alt):
            print(f"✅ Found model at: {full_alt}")
            MODEL_PATH = full_alt
            break

# Global model instance
_model = None

def get_model() -> YOLO:
    """Load model once and reuse (singleton pattern)."""
    global _model
    if _model is None:
        print(f"🔄 Loading YOLO model from: {MODEL_PATH}")
        try:
            _model = YOLO(MODEL_PATH)
            # Print model info to verify it loaded correctly
            print(f"✅ Model loaded successfully")
            print(f"   Classes: {len(_model.names)}")
            print(f"   Class names: {list(_model.names.values())}")
            
            # Verify this is your trained model (should have 7 classes)
            if len(_model.names) != 7:
                print(f"⚠️  WARNING: Expected 7 classes, but model has {len(_model.names)}")
                print(f"   This might be the wrong model file!")
                
        except Exception as e:
            print(f"❌ Failed to load model: {e}")
            raise
    return _model

def predict_from_bytes(image_bytes: bytes, confidence_threshold: float = 0.25) -> dict:
    """
    Run YOLO inference on raw image bytes.
    Returns detections with class names matching your 7-class dataset.
    """
    model = get_model()

    # Read and preprocess image
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img_array = np.array(image)
    img_h, img_w = img_array.shape[:2]

    print(f"📸 Processing image: {img_w}x{img_h}")

    # Run inference
    results = model.predict(
        source=img_array,
        conf=confidence_threshold,
        verbose=False,
        imgsz=640,
    )

    detections = []
    if results and results[0].boxes is not None:
        num_detections = len(results[0].boxes)
        print(f"🔍 Found {num_detections} raw detections")
        
        for box in results[0].boxes:
            cls_id = int(box.cls[0])
            confidence = float(box.conf[0])
            x1, y1, x2, y2 = box.xyxy[0].tolist()

            # Map class ID to name using YOUR dataset's class order
            class_name = CLASS_NAMES[cls_id] if cls_id < len(CLASS_NAMES) else "unknown"

            detections.append({
                "class": class_name,
                "label": CLASS_LABELS.get(class_name, class_name),
                "confidence": round(confidence, 3),
                "bbox": {
                    "x1": round(x1, 1),
                    "y1": round(y1, 1),
                    "x2": round(x2, 1),
                    "y2": round(y2, 1),
                    "width": round(x2 - x1, 1),
                    "height": round(y2 - y1, 1),
                },
            })
    else:
        print("⚠️  No detections found")

    return {
        "detections": detections,
        "image_width": img_w,
        "image_height": img_h,
        "model_used": os.path.basename(MODEL_PATH),
    }