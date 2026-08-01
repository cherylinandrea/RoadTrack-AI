# backend/verify_model.py
import os
import cv2
from ultralytics import YOLO
from pathlib import Path

# Check model file
model_path = Path("ml/models/yolo11_road.pt")
abs_path = Path.cwd() / model_path

print(f"=== MODEL VERIFICATION ===")
print(f"Looking for model at: {abs_path}")

if abs_path.exists():
    file_size = abs_path.stat().st_size / (1024 * 1024)
    print(f"✅ Model found! Size: {file_size:.2f} MB")
    
    # Load model
    print("\n🔄 Loading model...")
    model = YOLO(str(abs_path))
    
    print(f"✅ Model loaded successfully")
    print(f"   Classes: {len(model.names)}")
    print(f"   Class names: {list(model.names.values())}")
    
    # Test with a synthetic image
    print("\n📸 Testing with synthetic image...")
    import numpy as np
    test_img = np.ones((640, 640, 3), dtype=np.uint8) * 128
    results = model(test_img, conf=0.25)
    print(f"   Detections on blank image: {len(results[0].boxes)} (should be 0)")
    
    # Test with real image if available
    test_images = [
        "test.jpg", 
        "test.png", 
        "../test.jpg",
        "ml/datasets/road_damage_det/images/train/images/example.jpg"  # Adjust this
    ]
    
    found_test = False
    for test_path in test_images:
        if os.path.exists(test_path):
            print(f"\n📸 Testing with: {test_path}")
            img = cv2.imread(test_path)
            if img is not None:
                results = model(img, conf=0.25)
                print(f"   Detections found: {len(results[0].boxes)}")
                if len(results[0].boxes) > 0:
                    for box in results[0].boxes[:3]:
                        cls_id = int(box.cls[0])
                        conf = float(box.conf[0])
                        name = model.names[cls_id]
                        print(f"     {name}: {conf:.3f}")
                found_test = True
                break
    
    if not found_test:
        print("\n⚠️  No test image found. Please provide a test image path.")
        
else:
    print(f"❌ Model NOT found at: {abs_path}")
    print("\nChecking alternative locations...")
    
    alternatives = [
        "backend/ml/models/yolo11_road.pt",
        "../ml/models/yolo11_road.pt",
        "ml/models/yolo11_road.pt",
    ]
    
    for alt in alternatives:
        alt_path = Path(alt)
        if alt_path.exists():
            print(f"✅ Found at: {alt_path.absolute()}")

print("\n=== VERIFICATION COMPLETE ===")