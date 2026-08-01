"""
SCRIPT 5 of 5 — Export Model for Production
==============================================
After training and evaluating, this exports the model to ONNX format.

ONNX (Open Neural Network Exchange) is a universal format that:
  - Runs 2-3x faster than PyTorch in production
  - Works without a GPU (CPU-optimized)
  - Can be used in mobile apps, edge devices, web

Run with:
  python backend/ml/scripts/5_export.py
"""

import os
import sys
import shutil

BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "models")

print("=" * 60)
print("RoadSense AI — Model Export to ONNX")
print("=" * 60)


def export_to_onnx(model_path: str):
    from ultralytics import YOLO

    model = YOLO(model_path)
    print(f"\n🔄 Exporting: {model_path}")
    print("   This may take 1–2 minutes...")

    # Export to ONNX
    export_path = model.export(
        format    = "onnx",
        imgsz     = 640,
        opset     = 11,         # ONNX opset version (11 = widely compatible)
        simplify  = True,       # optimize the ONNX graph
        dynamic   = False,      # fixed input size (faster)
    )

    print(f"✅ ONNX model saved: {export_path}")

    # Copy to models directory with clean name
    onnx_dest = os.path.join(MODELS_DIR, "yolo11_road.onnx")
    shutil.copy2(export_path, onnx_dest)
    print(f"✅ Copied to: {onnx_dest}")

    return onnx_dest


def print_next_steps(onnx_path: str):
    print("\n" + "=" * 60)
    print("🎉 MODEL TRAINING PIPELINE COMPLETE!")
    print("=" * 60)
    print()
    print("You now have two model files:")
    print(f"  PyTorch model: {os.path.join(MODELS_DIR, 'yolo11_road.pt')}")
    print(f"  ONNX model:    {onnx_path}")
    print()
    print("To use your trained model in the backend:")
    print("─" * 40)
    print("1. Open: backend/.env")
    print("2. Change:")
    print("   YOLO_MODEL_PATH=yolo11m.pt")
    print("   → to:")
    print("   YOLO_MODEL_PATH=ml/models/yolo11_road.pt")
    print()
    print("3. Restart the backend server:")
    print("   (stop with Ctrl+C, then restart with uvicorn)")
    print()
    print("4. Test it: Upload a road image at http://localhost:8000/docs")
    print("   → POST /api/v1/detect")
    print()
    print("Model accuracy summary:")
    print("  - Detects: pothole, longitudinal_crack, transverse_crack,")
    print("             alligator_crack, surface_wear")
    print("  - Confidence threshold: 35% (adjust in yolo_service.py)")
    print()
    print("NEXT: Step 3 — Building the Next.js Frontend Dashboard")
    print("=" * 60)


if __name__ == "__main__":
    try:
        from ultralytics import YOLO
    except ImportError:
        print("❌ ultralytics not installed. Run: pip install ultralytics")
        sys.exit(1)

    model_path = os.path.join(MODELS_DIR, "yolo11_road.pt")

    if not os.path.exists(model_path):
        print(f"❌ Trained model not found at: {model_path}")
        print("   Run script 3 first: python ml/scripts/3_train.py")
        sys.exit(1)

    onnx_path = export_to_onnx(model_path)
    print_next_steps(onnx_path)
