# ================================================================
# GOOGLE COLAB TRAINING NOTEBOOK — RoadSense AI
# ================================================================
# 
# If your laptop doesn't have an Nvidia GPU, use Google Colab (FREE GPU).
#
# HOW TO USE:
#   1. Go to: https://colab.research.google.com
#   2. File → New Notebook
#   3. Runtime → Change Runtime Type → T4 GPU → Save
#   4. Copy each CELL below into a separate Colab cell and run them
#      in order (Shift+Enter to run each cell)
# ================================================================


# ─── CELL 1: Install dependencies ────────────────────────────────────────
"""
!pip install ultralytics roboflow -q
import torch
print(f"GPU available: {torch.cuda.is_available()}")
print(f"GPU name: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'None'}")
"""

# ─── CELL 2: Download dataset from Roboflow ──────────────────────────────
"""
from roboflow import Roboflow

# Paste your Roboflow API key here (get it from roboflow.com → Settings → API)
RF_API_KEY = "YOUR_ROBOFLOW_API_KEY_HERE"

rf = Roboflow(api_key=RF_API_KEY)
project = rf.workspace("university-of-warwick").project("road-damage-detection-uewpz")
dataset = project.version(4).download("yolov8")

print(f"Dataset downloaded to: {dataset.location}")
"""

# ─── CELL 3: Train YOLOv11 ───────────────────────────────────────────────
"""
from ultralytics import YOLO
import os

# Load medium model (downloads automatically)
model = YOLO("yolo11m.pt")

# Find the downloaded dataset YAML
dataset_yaml = dataset.location + "/data.yaml"

# Train the model
results = model.train(
    data      = dataset_yaml,
    epochs    = 100,           # 100 epochs takes ~1.5hrs on Colab T4
    imgsz     = 640,
    batch     = 32,            # Colab T4 can handle batch 32
    lr0       = 0.01,
    device    = 0,             # use GPU
    project   = "/content/runs",
    name      = "roadsense_v1",
    hsv_h     = 0.015,
    hsv_s     = 0.7,
    hsv_v     = 0.4,
    fliplr    = 0.5,
    mosaic    = 1.0,
    patience  = 20,
    save      = True,
    plots     = True,
)

print("Training complete!")
print(f"Best model: /content/runs/roadsense_v1/weights/best.pt")
"""

# ─── CELL 4: Evaluate the model ──────────────────────────────────────────
"""
# Load best trained model
best_model = YOLO("/content/runs/roadsense_v1/weights/best.pt")

# Run validation
metrics = best_model.val(data=dataset_yaml, split="val")

print(f"mAP@0.50:      {metrics.results_dict['metrics/mAP50(B)']:.3f}")
print(f"mAP@0.50:0.95: {metrics.results_dict['metrics/mAP50-95(B)']:.3f}")
print(f"Precision:     {metrics.results_dict['metrics/precision(B)']:.3f}")
print(f"Recall:        {metrics.results_dict['metrics/recall(B)']:.3f}")
"""

# ─── CELL 5: Download trained model to your PC ───────────────────────────
"""
# This downloads the best.pt file to your computer
from google.colab import files
files.download("/content/runs/roadsense_v1/weights/best.pt")

# After download:
# Move the file to: C:\\Projects\\roadsense-ai\\backend\\ml\\models\\yolo11_road.pt
"""

# ─── CELL 6 (Optional): Test on a sample image ───────────────────────────
"""
import cv2
from google.colab.patches import cv2_imshow

# Upload a test road image first (Files panel → Upload)
test_image = "/content/your_road_image.jpg"   # change this filename

results = best_model.predict(test_image, conf=0.35)
annotated = results[0].plot()
cv2_imshow(annotated)
print(f"Found {len(results[0].boxes)} defects")
"""
