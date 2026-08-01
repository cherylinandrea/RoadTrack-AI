# backend/test_detection.py
from ultralytics import YOLO
import cv2
import os

model_path = "ml/models/yolo11_road.pt"
model = YOLO(model_path)

# Use ANY image you have (even from Google)
test_image = "path/to/a/pothole/image.jpg"  # CHANGE THIS

if os.path.exists(test_image):
    img = cv2.imread(test_image)
    results = model(img, conf=0.25)
    
    print(f"Detections: {len(results[0].boxes)}")
    for box in results[0].boxes:
        cls_id = int(box.cls[0])
        conf = float(box.conf[0])
        name = model.names[cls_id]
        print(f"  {name}: {conf:.3f}")
else:
    print(f"Image not found: {test_image}")