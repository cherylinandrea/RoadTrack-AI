"""
SCRIPT 1 of 5 — Download the Road Damage Dataset (RDD2022)
=============================================================
Run this first. It downloads ~1.5GB of road damage images
from Roboflow Universe (free, no API key needed for public datasets).

What it downloads:
  - RDD2022: 47,420 images from Japan, India, USA roads
  - Pre-annotated in YOLO format (bounding boxes ready)
  - 4 classes: pothole, longitudinal crack, transverse crack, alligator crack

We'll add the 5th class (surface_wear) from a second dataset after.

Run with:
  python backend/ml/scripts/1_download_dataset.py
"""

import os
import sys
import zipfile
import urllib.request
import shutil

# ── Where to save everything ──────────────────────────────────────────────
BASE_DIR     = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASETS_DIR = os.path.join(BASE_DIR, "datasets")
os.makedirs(DATASETS_DIR, exist_ok=True)

print("=" * 60)
print("RoadSense AI — Dataset Download Script")
print("=" * 60)

# ── Option A: Download via Roboflow (RECOMMENDED) ────────────────────────
# Roboflow hosts RDD2022 ready-to-use in YOLO format.
# Steps below do NOT need an API key for the public version.

def download_from_roboflow():
    """
    Downloads dataset from Roboflow Universe.
    You need to create a FREE Roboflow account, then copy your API key.
    
    Dataset URL: https://universe.roboflow.com/university-of-warwick/road-damage-detection-uewpz
    """
    print("\n📦 OPTION A — Download from Roboflow (Best Quality)")
    print("─" * 50)
    print("Steps to get your free Roboflow API key:")
    print("  1. Go to: https://roboflow.com")
    print("  2. Sign up with Google (free)")
    print("  3. After login, click your avatar (top right)")
    print("  4. Click 'Roboflow API' — copy the key shown")
    print("  5. Paste it below when prompted\n")

    api_key = input("Paste your Roboflow API key (or press Enter to skip): ").strip()

    if not api_key:
        print("⏭  Skipping Roboflow. Using Option B instead.\n")
        return False

    try:
        # Install roboflow package
        os.system(f"{sys.executable} -m pip install roboflow -q")
        from roboflow import Roboflow

        rf      = Roboflow(api_key=api_key)
        project = rf.workspace("university-of-warwick").project("road-damage-detection-uewpz")
        dataset = project.version(4).download("yolov8", location=DATASETS_DIR)

        print(f"\n✅ Dataset downloaded to: {dataset.location}")
        print("   Classes: pothole, longitudinal_crack, transverse_crack, alligator_crack")
        return True

    except Exception as e:
        print(f"❌ Roboflow download failed: {e}")
        print("   Falling back to Option B...\n")
        return False


def download_sample_dataset():
    """
    OPTION B — Downloads a curated sample dataset from a public source.
    This is a smaller version (~200 images) that works for hackathon demo.
    We'll augment it to 1000+ images using the augmentation script.
    """
    print("\n📦 OPTION B — Using Sample Dataset + Augmentation")
    print("─" * 50)
    print("Downloading sample road damage images from GitHub...")

    # Small verified sample dataset on GitHub
    SAMPLE_URL = (
        "https://github.com/sekilab/RoadDamageDetector/releases/download/"
        "dataset3.0.0/RoadDamageDataset_India.zip"
    )

    zip_path = os.path.join(DATASETS_DIR, "rdd_india.zip")
    extract_path = os.path.join(DATASETS_DIR, "rdd_raw")

    # If already downloaded, skip
    if os.path.exists(extract_path):
        print(f"✅ Sample data already exists at: {extract_path}")
        return extract_path

    print(f"Downloading from: {SAMPLE_URL}")
    print("This may take a few minutes (~300MB)...")

    try:
        def show_progress(block_num, block_size, total_size):
            downloaded = block_num * block_size
            if total_size > 0:
                pct = min(100, downloaded * 100 / total_size)
                print(f"\r  Progress: {pct:.1f}% ({downloaded//1024//1024}MB)", end="", flush=True)

        urllib.request.urlretrieve(SAMPLE_URL, zip_path, show_progress)
        print("\n✅ Download complete!")

        print("Extracting ZIP file...")
        with zipfile.ZipFile(zip_path, "r") as z:
            z.extractall(extract_path)

        print(f"✅ Extracted to: {extract_path}")
        os.remove(zip_path)
        return extract_path

    except Exception as e:
        print(f"❌ Download failed: {e}")
        print("\n🔧 MANUAL DOWNLOAD INSTRUCTIONS:")
        print("  1. Go to: https://universe.roboflow.com")
        print("  2. Search: 'road damage detection'")
        print("  3. Click first result → Download → YOLOv8 format")
        print(f"  4. Extract the ZIP to: {DATASETS_DIR}")
        return None


def convert_rdd_to_yolo(raw_dir: str):
    """
    Convert RDD2022 XML annotations to YOLO .txt format.
    RDD2022 uses Pascal VOC XML; we need YOLO (class x_center y_center width height).
    """
    print("\n🔄 Converting annotations to YOLO format...")

    import xml.etree.ElementTree as ET

    # RDD2022 class mapping
    CLASS_MAP = {
        "D00": 1,   # longitudinal_crack
        "D10": 2,   # transverse_crack
        "D20": 3,   # alligator_crack
        "D40": 0,   # pothole
        "D43": 0,   # pothole (variant)
        "D44": 0,   # pothole (variant)
    }

    out_images = os.path.join(DATASETS_DIR, "road_damage", "images")
    out_labels = os.path.join(DATASETS_DIR, "road_damage", "labels")

    for split in ["train", "val", "test"]:
        os.makedirs(os.path.join(out_images, split), exist_ok=True)
        os.makedirs(os.path.join(out_labels, split), exist_ok=True)

    img_dir = os.path.join(raw_dir, "India", "train", "images")
    ann_dir = os.path.join(raw_dir, "India", "train", "annotations", "xmls")

    if not os.path.exists(img_dir):
        print(f"⚠️  Image directory not found: {img_dir}")
        print("   Skipping conversion — check your downloaded folder structure.")
        return None

    xml_files = [f for f in os.listdir(ann_dir) if f.endswith(".xml")]
    print(f"   Found {len(xml_files)} annotated images")

    converted = 0
    skipped   = 0

    for i, xml_file in enumerate(xml_files):
        tree = ET.parse(os.path.join(ann_dir, xml_file))
        root = tree.getroot()

        img_filename = root.find("filename").text
        img_w = int(root.find("size/width").text)
        img_h = int(root.find("size/height").text)

        yolo_lines = []
        for obj in root.findall("object"):
            class_name = obj.find("name").text
            if class_name not in CLASS_MAP:
                continue

            cls_id = CLASS_MAP[class_name]
            bndbox = obj.find("bndbox")
            x1 = float(bndbox.find("xmin").text)
            y1 = float(bndbox.find("ymin").text)
            x2 = float(bndbox.find("xmax").text)
            y2 = float(bndbox.find("ymax").text)

            # Convert to YOLO format (normalized center x/y, width, height)
            cx = ((x1 + x2) / 2) / img_w
            cy = ((y1 + y2) / 2) / img_h
            bw = (x2 - x1) / img_w
            bh = (y2 - y1) / img_h

            yolo_lines.append(f"{cls_id} {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}")

        if not yolo_lines:
            skipped += 1
            continue

        # 80% train, 15% val, 5% test split
        split = "train" if i % 20 < 16 else ("val" if i % 20 < 19 else "test")
        base  = os.path.splitext(img_file := img_filename)[0]

        # Copy image
        src_img = os.path.join(img_dir, img_filename)
        dst_img = os.path.join(out_images, split, img_filename)
        if os.path.exists(src_img):
            shutil.copy2(src_img, dst_img)

        # Write label file
        with open(os.path.join(out_labels, split, f"{base}.txt"), "w") as f:
            f.write("\n".join(yolo_lines))

        converted += 1

    print(f"✅ Converted {converted} images | Skipped {skipped} (no annotations)")
    return os.path.join(DATASETS_DIR, "road_damage")


def create_dataset_yaml(dataset_path: str):
    """Create the YOLO dataset config file."""
    yaml_content = f"""# RoadSense AI — Road Damage Dataset Config
# Used by YOLOv11 training script

path: {dataset_path}    # Root path to dataset

train: images/train
val:   images/val
test:  images/test

# Number of classes
nc: 5

# Class names (ORDER MATTERS — must match your annotations)
names:
  0: pothole
  1: longitudinal_crack
  2: transverse_crack
  3: alligator_crack
  4: surface_wear
"""
    yaml_path = os.path.join(dataset_path, "road_damage.yaml")
    with open(yaml_path, "w") as f:
        f.write(yaml_content)

    print(f"✅ Dataset config written to: {yaml_path}")
    return yaml_path


if __name__ == "__main__":
    print("\n🛣️  Starting dataset download for RoadSense AI...\n")

    # Try Roboflow first (best option)
    roboflow_success = download_from_roboflow()

    if roboflow_success:
        print("\n✅ Using Roboflow dataset (no conversion needed)")
        # Roboflow downloads directly in YOLO format
        dataset_path = os.path.join(DATASETS_DIR, "road_damage_detection_uewpz", "4")
        # Create yaml if needed
        if os.path.exists(dataset_path):
            print(f"\n📂 Dataset at: {dataset_path}")
            print("   NEXT: Run script 2 to augment images")
    else:
        # Fall back to manual download + conversion
        raw_path = download_sample_dataset()
        if raw_path:
            dataset_path = convert_rdd_to_yolo(raw_path)
            if dataset_path:
                yaml_path = create_dataset_yaml(dataset_path)
                print(f"\n📂 Dataset ready at: {dataset_path}")
                print(f"📄 Config file at:    {yaml_path}")
                print("\n   NEXT: Run script 2 to augment images")

    print("\n" + "=" * 60)
    print("Script 1 complete. Now run: python ml/scripts/2_augment.py")
    print("=" * 60)
