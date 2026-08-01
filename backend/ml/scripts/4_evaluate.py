"""
SCRIPT 4 of 5 — Model Evaluation
===================================
After training, this script:
  1. Runs the model on your test images
  2. Shows accuracy metrics (mAP, Precision, Recall)
  3. Generates visual prediction examples
  4. Tells you whether the model is good enough for production

Run with:
  python backend/ml/scripts/4_evaluate.py
"""

import os
import sys
import json
import cv2
import numpy as np
from pathlib import Path

BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "models")
RUNS_DIR   = os.path.join(BASE_DIR, "runs")
EVAL_DIR   = os.path.join(BASE_DIR, "evaluation_results")
os.makedirs(EVAL_DIR, exist_ok=True)

CLASS_NAMES = ["pothole", "longitudinal_crack", "transverse_crack", "alligator_crack", "surface_wear"]
COLORS      = [(220, 50, 50), (50, 180, 50), (50, 50, 220), (220, 180, 50), (180, 50, 220)]

print("=" * 60)
print("RoadSense AI — Model Evaluation")
print("=" * 60)


def find_model():
    """Find the trained model file."""
    candidates = [
        os.path.join(MODELS_DIR, "yolo11_road.pt"),
        os.path.join(RUNS_DIR, "roadsense_v1", "weights", "best.pt"),
        os.path.join(RUNS_DIR, "roadsense_v1", "weights", "last.pt"),
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return None


def run_validation(model, yaml_path: str):
    """Run official YOLO validation on test set."""
    print("\n📊 Running Validation on Test Set...")
    print("   This tests the model on images it has NEVER seen during training.\n")

    metrics = model.val(
        data   = yaml_path,
        split  = "test",       # use test set
        imgsz  = 640,
        conf   = 0.35,          # detection threshold
        iou    = 0.5,
        verbose= True,
    )

    return metrics


def visualize_predictions(model, num_samples: int = 10):
    """
    Run inference on random test images and draw prediction boxes.
    Saves visual results to evaluation_results/ folder.
    """
    print(f"\n🖼️  Generating {num_samples} visual prediction examples...")

    # Find test images
    datasets_dir = os.path.join(BASE_DIR, "datasets")
    test_images  = []

    for root, _, files in os.walk(datasets_dir):
        if "test" in root and "images" in root:
            for f in files:
                if f.lower().endswith((".jpg", ".png", ".jpeg")):
                    test_images.append(os.path.join(root, f))

    if not test_images:
        print("⚠️  No test images found — checking validation set...")
        for root, _, files in os.walk(datasets_dir):
            if "val" in root and "images" in root:
                for f in files:
                    if f.lower().endswith((".jpg", ".png", ".jpeg")):
                        test_images.append(os.path.join(root, f))

    if not test_images:
        print("❌ No images found to visualize.")
        return

    # Randomly sample
    import random
    samples = random.sample(test_images, min(num_samples, len(test_images)))

    print(f"   Found {len(test_images)} test images. Visualizing {len(samples)}...")

    for i, img_path in enumerate(samples):
        img    = cv2.imread(img_path)
        if img is None:
            continue

        h, w   = img.shape[:2]
        results = model.predict(img, conf=0.35, verbose=False)

        # Draw bounding boxes on image
        for box in results[0].boxes:
            cls_id     = int(box.cls[0])
            confidence = float(box.conf[0])
            x1, y1, x2, y2 = [int(v) for v in box.xyxy[0]]

            color      = COLORS[cls_id % len(COLORS)]
            class_name = CLASS_NAMES[cls_id] if cls_id < len(CLASS_NAMES) else f"class_{cls_id}"
            label      = f"{class_name} {confidence:.2f}"

            # Draw rectangle
            cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)

            # Draw label background
            (lw, lh), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
            cv2.rectangle(img, (x1, y1 - lh - 8), (x1 + lw, y1), color, -1)

            # Draw label text
            cv2.putText(img, label, (x1, y1 - 4),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

        # Add "RoadSense AI" watermark
        cv2.putText(img, "RoadSense AI", (10, h - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 200, 255), 2)

        # Save result
        out_path = os.path.join(EVAL_DIR, f"prediction_{i+1:02d}.jpg")
        cv2.imwrite(out_path, img)
        print(f"   Saved: prediction_{i+1:02d}.jpg ({len(results[0].boxes)} detections)")

    print(f"\n✅ Visual results saved to: {EVAL_DIR}")
    print("   Open these images in VS Code to see what the model detects!")


def print_metric_report(metrics):
    """Print a human-readable evaluation report."""
    print("\n" + "=" * 60)
    print("📋 EVALUATION REPORT — RoadSense AI Model")
    print("=" * 60)

    try:
        r = metrics.results_dict
        map50    = r.get("metrics/mAP50(B)", 0)
        map5095  = r.get("metrics/mAP50-95(B)", 0)
        prec     = r.get("metrics/precision(B)", 0)
        recall   = r.get("metrics/recall(B)", 0)

        print(f"\n  mAP@0.50      : {map50:.3f}   (target: >0.70) {'✅' if map50 > 0.70 else '⚠️'}")
        print(f"  mAP@0.50:0.95 : {map5095:.3f}  (target: >0.45) {'✅' if map5095 > 0.45 else '⚠️'}")
        print(f"  Precision     : {prec:.3f}   (target: >0.70) {'✅' if prec > 0.70 else '⚠️'}")
        print(f"  Recall        : {recall:.3f}   (target: >0.75) {'✅' if recall > 0.75 else '⚠️'}")

        print("\n  What these mean:")
        print("  ─────────────────────────────────────────────────────")
        print("  mAP@0.50      = % of real defects correctly detected")
        print("  Precision     = % of detections that are actually real")
        print("  Recall        = % of real defects the model didn't miss")

        if map50 > 0.70:
            print("\n  ✅ Model is READY for hackathon demo!")
            print("     Update .env: YOLO_MODEL_PATH=ml/models/yolo11_road.pt")
        elif map50 > 0.50:
            print("\n  ⚠️  Model is ACCEPTABLE for demo but could be improved.")
            print("     Consider training for more epochs or adding more data.")
        else:
            print("\n  ❌ Model accuracy is LOW. Possible reasons:")
            print("     - Not enough training images (need 500+)")
            print("     - Not enough epochs (try 100+)")
            print("     - Images don't match your target roads")

    except Exception as e:
        print(f"\n  (Could not parse metrics automatically: {e})")
        print("  Check runs/roadsense_v1/results.csv for full metrics")

    print("=" * 60)


def find_dataset_yaml():
    """Auto-detect the dataset YAML file."""
    datasets_dir = os.path.join(BASE_DIR, "datasets")
    for root, dirs, files in os.walk(datasets_dir):
        for f in files:
            if f.endswith(".yaml") or f.endswith(".yml"):
                path = os.path.join(root, f)
                # Quick check it's a YOLO dataset yaml
                with open(path) as fp:
                    content = fp.read()
                    if "nc:" in content or "names:" in content:
                        return path
    return None


if __name__ == "__main__":
    try:
        from ultralytics import YOLO
    except ImportError:
        print("❌ ultralytics not installed. Run: pip install ultralytics")
        sys.exit(1)

    # Find model
    model_path = find_model()
    if not model_path:
        print("❌ Trained model not found!")
        print("   Run script 3 first: python ml/scripts/3_train.py")
        sys.exit(1)

    print(f"\n✅ Using model: {model_path}")
    model = YOLO(model_path)

    # Find dataset config
    yaml_path = find_dataset_yaml()

    # Run validation
    if yaml_path:
        metrics = run_validation(model, yaml_path)
        print_metric_report(metrics)
    else:
        print("⚠️  Dataset YAML not found — skipping validation metrics")
        print("   Will still generate visual predictions from any images found")

    # Generate visual examples
    visualize_predictions(model, num_samples=10)

    print("\n" + "=" * 60)
    print("Script 4 complete. Now run: python ml/scripts/5_export.py")
    print("=" * 60)
