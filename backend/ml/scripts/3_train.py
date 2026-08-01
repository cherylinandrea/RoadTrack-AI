"""
SCRIPT 3 of 5 — YOLOv11 Model Training
=========================================
This is the main training script.

It fine-tunes YOLOv11 on your road damage dataset.
The model learns to detect 5 types of road damage from images.

Training time estimates:
  - CPU only (laptop):        ~6–12 hours for 50 epochs (not recommended)
  - GPU (Google Colab free):  ~1–2 hours for 100 epochs  
  - GPU (RTX 3060+):          ~30–45 min for 100 epochs
  - GPU (RTX 4060):          ~15–20 min for 100 epochs -- my laptop 
           Instructions for Colab are in the instructions file.

Run with:
  python backend/ml/scripts/3_train.py

Or on Colab: Copy this file's contents into a Colab cell and run.
"""

import os
import sys
import time
from pathlib import Path

# ── Config ────────────────────────────────────────────────────────────────
BASE_DIR     = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASETS_DIR = os.path.join(BASE_DIR, "datasets")
MODELS_DIR   = os.path.join(BASE_DIR, "models")
RUNS_DIR     = os.path.join(BASE_DIR, "runs")
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(RUNS_DIR, exist_ok=True)

def _check_gpu():
    """Check if CUDA GPU is available."""
    try:
        import torch
        available = torch.cuda.is_available()
        if available:
            name = torch.cuda.get_device_name(0)
            print(f"✅ GPU detected: {name}")
        else:
            print("⚠️  No GPU detected — training on CPU (will be slow)")
            print("   Consider using Google Colab for faster training")
        return available
    except ImportError:
        return False

# ── Training Configuration ────────────────────────────────────────────────
TRAINING_CONFIG = {
    # Model size — tradeoff between speed and accuracy:
    #   yolo11n.pt → fastest, least accurate (use if CPU only)
    #   yolo11s.pt → fast, decent accuracy
    #   yolo11m.pt → balanced (RECOMMENDED for hackathon)
    #   yolo11l.pt → most accurate, needs good GPU
    "model":    "yolo11m.pt",

    # Number of training cycles
    # More = better accuracy, but takes longer
    # For hackathon: 50 epochs is sufficient
    # For production: 150–200 epochs
    "epochs":   50,

    # Image size (pixels) — must be multiple of 32
    # 640 is the YOLO standard — don't change this
    "imgsz":    640,

    # How many images to process at once
    # Reduce to 8 if you get "out of memory" errors
    # Increase to 32 if you have a powerful GPU
    "batch":    16,

    # Learning rate — controls how fast the model learns
    # Lower = more stable, higher = faster but may overshoot
    "lr0":      0.01,

    # Use GPU if available, else CPU
    # 'cuda' = Nvidia GPU, 'cpu' = processor only, 'mps' = Apple Silicon
    "device":   "0" if _check_gpu() else "cpu",

    # Where to save training results
    "project":  RUNS_DIR,
    "name":     "roadsense_v1",
}




def find_dataset_yaml():
    """Auto-detect the dataset YAML file."""
    # Search common locations
    candidates = []
    for root, dirs, files in os.walk(DATASETS_DIR):
        for f in files:
            if f.endswith(".yaml") or f.endswith(".yml"):
                candidates.append(os.path.join(root, f))

    if not candidates:
        return None

    # Prefer files named 'data.yaml' or 'road_damage.yaml'
    for c in candidates:
        if "data" in c.lower() or "road" in c.lower():
            return c

    return candidates[0]   # return first found


def verify_dataset(yaml_path: str) -> bool:
    """Check that the dataset has images and labels."""
    import yaml

    with open(yaml_path, "r") as f:
        config = yaml.safe_load(f)

    dataset_root = config.get("path", os.path.dirname(yaml_path))
    train__path = config.get("train", "images/train")
    train_dir    = os.path.join(dataset_root, train__path)

    if not os.path.exists(train_dir):
        print(f"❌ Training images not found at: {train_dir}")
        return False

    count = len([f for f in os.listdir(train_dir)
                 if f.lower().endswith((".jpg", ".png", ".jpeg"))])
    print(f"✅ Found {count} training images")

    if count < 50:
        print("⚠️  Very few training images. Consider downloading more data.")
        print("   The model may not train well. Minimum recommended: 200 images.")

    return count > 0


def train():
    """Run YOLOv11 fine-tuning."""
    print("=" * 60)
    print("RoadSense AI — YOLOv11 Training")
    print("=" * 60)

    # ── Import Ultralytics ────────────────────────────────────────────
    try:
        from ultralytics import YOLO
    except ImportError:
        print("❌ ultralytics not installed.")
        print("   Run: pip install ultralytics")
        sys.exit(1)

    # ── Find dataset YAML ─────────────────────────────────────────────
    yaml_path = find_dataset_yaml()
    if not yaml_path:
        print("❌ Dataset YAML not found!")
        print(f"   Run script 1 first: python ml/scripts/1_download_dataset.py")
        sys.exit(1)

    print(f"\n📄 Using dataset config: {yaml_path}")

    # ── Verify dataset ────────────────────────────────────────────────
    if not verify_dataset(yaml_path):
        print("❌ Dataset verification failed. Check your dataset folder.")
        sys.exit(1)

    # ── Check GPU ─────────────────────────────────────────────────────
    _check_gpu()

    # ── Print training config ─────────────────────────────────────────
    print("\n⚙️  Training Configuration:")
    print("─" * 40)
    for k, v in TRAINING_CONFIG.items():
        print(f"   {k:12s}: {v}")
    print("─" * 40)

    confirm = input("\nStart training? (y/n): ").strip().lower()
    if confirm != "y":
        print("Training cancelled.")
        sys.exit(0)


    # FIX: PyTorch 2.6+ compatibility - allow loading the model
    # ── Load base model ───────────────────────────────────────────────
    print(f"\n🔄 Loading base model: {TRAINING_CONFIG['model']}")
    print("   (Downloads ~40MB automatically if not cached)")

    import torch
    _original_load = torch.load
    def _patched_load(f, map_location=None, pickle_module=None, *, weights_only=True, **kwargs):
        return _original_load(f, map_location=map_location, pickle_module=pickle_module, weights_only=False, **kwargs)
    torch.load = _patched_load

    # FIX: PyTorch 2.6+ compatibility - add ALL required classes at once
    import torch
    import torch.serialization
    from torch.nn.modules.container import Sequential
    from torch.nn.modules.conv import Conv2d
    from torch.nn.modules.batchnorm import BatchNorm2d
    from torch.nn.modules.activation import SiLU, Hardswish

    from ultralytics.nn.tasks import DetectionModel
    from ultralytics.nn.modules.conv import Conv
    from ultralytics.nn.modules.block import DFL, C2f, SPP, SPPF, C3k2
    from ultralytics.nn.modules.head import Detect

    # Add all classes to safe globals
    torch.serialization.add_safe_globals([
    # PyTorch built-in modules
    Sequential, Conv2d, BatchNorm2d, SiLU, Hardswish, 
    # Ultralytics core
    DetectionModel,
    # Ultralytics modules
    Conv, DFL, C2f, SPP, SPPF, C3k2,
    # Head modules
    Detect, ])


    model = YOLO(TRAINING_CONFIG["model"])

    # ── Start training ────────────────────────────────────────────────
    print("\n🚀 Training started! Watch the metrics below:")
    print("   box_loss: detection accuracy (lower = better)")
    print("   cls_loss: classification accuracy (lower = better)")
    print("   mAP50:    main accuracy metric (higher = better, max 1.0)\n")

    start_time = time.time()

    results = model.train(
        data      = yaml_path,
        epochs    = TRAINING_CONFIG["epochs"],
        imgsz     = TRAINING_CONFIG["imgsz"],
        batch     = TRAINING_CONFIG["batch"],
        lr0       = TRAINING_CONFIG["lr0"],
        device    = TRAINING_CONFIG["device"],
        project   = TRAINING_CONFIG["project"],
        name      = TRAINING_CONFIG["name"],

        # Augmentation settings (built into YOLO)
        hsv_h     = 0.015,   # hue variation (color shift)
        hsv_s     = 0.7,     # saturation variation
        hsv_v     = 0.4,     # brightness variation
        fliplr    = 0.5,     # 50% chance of horizontal flip
        flipud    = 0.0,     # no vertical flip (roads aren't upside down)
        mosaic    = 1.0,     # combine 4 images (powerful augmentation)
        mixup     = 0.1,     # blend two images together
        degrees   = 5.0,     # slight rotation (±5°)

        # Optimization settings
        optimizer = "AdamW",
        patience  = 20,       # stop early if no improvement for 20 epochs
        save      = True,
        plots     = True,     # save training charts
        verbose   = True,
    )

    elapsed = (time.time() - start_time) / 60
    print(f"\n⏱️  Training completed in {elapsed:.1f} minutes")

    # ── Copy best model to models folder ──────────────────────────────
    best_model_src  = os.path.join(RUNS_DIR, TRAINING_CONFIG["name"], "weights", "best.pt")
    best_model_dst  = os.path.join(MODELS_DIR, "yolo11_road.pt")
    last_model_dst  = os.path.join(MODELS_DIR, "yolo11_road_last.pt")

    if os.path.exists(best_model_src):
        import shutil
        shutil.copy2(best_model_src, best_model_dst)
        print(f"\n✅ Best model saved to: {best_model_dst}")
        print(f"   Update your .env file:")
        print(f"   YOLO_MODEL_PATH=ml/models/yolo11_road.pt")
    else:
        print("⚠️  Could not find best.pt — check the runs/ folder manually")

    # ── Print final metrics ────────────────────────────────────────────
    print("\n📊 Training Results:")
    print("─" * 40)
    try:
        metrics = results.results_dict
        print(f"   mAP@0.50:      {metrics.get('metrics/mAP50(B)', 0):.3f}")
        print(f"   mAP@0.50:0.95: {metrics.get('metrics/mAP50-95(B)', 0):.3f}")
        print(f"   Precision:     {metrics.get('metrics/precision(B)', 0):.3f}")
        print(f"   Recall:        {metrics.get('metrics/recall(B)', 0):.3f}")
    except:
        print("   (Check runs/roadsense_v1/results.csv for full metrics)")
    print("─" * 40)

    print("\n" + "=" * 60)
    print("Script 3 complete. Now run: python ml/scripts/4_evaluate.py")
    print("=" * 60)


if __name__ == "__main__":
    train()
