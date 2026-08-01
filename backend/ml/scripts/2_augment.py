"""
SCRIPT 2 of 5 — Image Augmentation
=====================================
Road damage datasets are often small. Augmentation creates
new training variations from existing images to improve model accuracy.

This script takes your downloaded images and generates:
  - Brightness/contrast variations (simulate day/night/cloudy)
  - Horizontal flips (roads look the same flipped left-right)
  - Gaussian blur (simulate motion blur from moving vehicle)
  - Noise (simulate low-quality cameras)

Goal: Expand ~500 annotated images → ~2000+ training samples

Run with:
  python backend/ml/scripts/2_augment.py
"""

import os
import cv2
import random
import shutil
import numpy as np
from pathlib import Path

# ── Config ────────────────────────────────────────────────────────────────
BASE_DIR     = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASETS_DIR = os.path.join(BASE_DIR, "datasets")

# Auto-detect dataset folder
def find_dataset_path():
    """Find the dataset directory automatically."""
    candidates = [
        os.path.join(DATASETS_DIR, "road_damage"),
        os.path.join(DATASETS_DIR, "road_damage_detection_uewpz", "4"),
    ]
    for c in candidates:
        if os.path.exists(os.path.join(c, "images")):
            return c

    # Search for any folder with images/train
    for item in os.listdir(DATASETS_DIR):
        path = os.path.join(DATASETS_DIR, item)
        if os.path.isdir(path) and os.path.exists(os.path.join(path, "images", "train")):
            return path

    return None


DATASET_PATH = find_dataset_path()
AUGMENT_FACTOR = 3   # Create 3 augmented copies per original image

print("=" * 60)
print("RoadSense AI — Image Augmentation Script")
print("=" * 60)


# ── Augmentation functions ────────────────────────────────────────────────

def adjust_brightness(image, factor_range=(0.5, 1.5)):
    """Make image brighter or darker."""
    factor = random.uniform(*factor_range)
    hsv    = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:, :, 2] = np.clip(hsv[:, :, 2] * factor, 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)


def add_gaussian_noise(image, std_range=(5, 25)):
    """Add random noise — simulates grainy camera footage."""
    std   = random.uniform(*std_range)
    noise = np.random.normal(0, std, image.shape).astype(np.float32)
    noisy = np.clip(image.astype(np.float32) + noise, 0, 255)
    return noisy.astype(np.uint8)


def apply_blur(image, kernel_range=(3, 7)):
    """Blur image — simulates motion blur from a moving vehicle."""
    k = random.choice([k for k in range(*kernel_range) if k % 2 == 1])
    return cv2.GaussianBlur(image, (k, k), 0)


def horizontal_flip(image, labels):
    """
    Flip image left-right and update bounding box coordinates.
    YOLO format: [class cx cy w h] — cx becomes 1-cx after flip.
    """
    flipped_img    = cv2.flip(image, 1)
    flipped_labels = []
    for label in labels:
        parts = label.strip().split()
        if len(parts) == 5:
            cls, cx, cy, w, h = parts
            # Mirror the x-center: new_cx = 1 - cx
            flipped_labels.append(f"{cls} {1 - float(cx):.6f} {cy} {w} {h}")
    return flipped_img, flipped_labels


def adjust_contrast(image, alpha_range=(0.7, 1.3)):
    """Adjust image contrast."""
    alpha = random.uniform(*alpha_range)
    return np.clip(image.astype(np.float32) * alpha, 0, 255).astype(np.uint8)


def augment_image(image, labels, aug_id):
    """
    Apply a deterministic augmentation based on aug_id.
    This ensures variety across the 3 copies per image.
    """
    aug = aug_id % 6   # 6 augmentation types, cycle through them

    if aug == 0:
        return adjust_brightness(image), labels

    elif aug == 1:
        img, lbs = horizontal_flip(image, labels)
        return img, lbs

    elif aug == 2:
        return add_gaussian_noise(image), labels

    elif aug == 3:
        img = adjust_brightness(image, (0.4, 0.7))   # dark (night-like)
        return img, labels

    elif aug == 4:
        img = apply_blur(image)
        return img, labels

    elif aug == 5:
        img = adjust_contrast(image)
        img = add_gaussian_noise(img, (3, 10))
        return img, labels

    return image, labels


# ── Main augmentation loop ────────────────────────────────────────────────

def augment_split(split: str):
    """Augment a train/val/test split."""
    img_dir = os.path.join(DATASET_PATH, "images", split)
    lbl_dir = os.path.join(DATASET_PATH, "labels", split)

    if not os.path.exists(img_dir):
        print(f"⚠️  {split} images folder not found at: {img_dir}")
        return 0

    image_files = [
        f for f in os.listdir(img_dir)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
        and not f.startswith("aug_")   # skip already-augmented images
    ]

    if not image_files:
        print(f"⚠️  No images found in {img_dir}")
        return 0

    print(f"\n🔄 Augmenting {split} split: {len(image_files)} original images")
    created = 0

    for img_file in image_files:
        base      = os.path.splitext(img_file)[0]
        img_path  = os.path.join(img_dir, img_file)
        lbl_path  = os.path.join(lbl_dir, f"{base}.txt")

        # Load image
        image = cv2.imread(img_path)
        if image is None:
            continue

        # Load labels (empty list if no label file)
        labels = []
        if os.path.exists(lbl_path):
            with open(lbl_path, "r") as f:
                labels = f.readlines()

        # Create AUGMENT_FACTOR augmented copies
        # Only augment train set — val/test should remain real images
        if split != "train":
            continue

        for aug_id in range(AUGMENT_FACTOR):
            aug_img, aug_lbs = augment_image(image.copy(), labels[:], aug_id)

            # Save augmented image
            aug_img_name = f"aug_{aug_id}_{img_file}"
            cv2.imwrite(os.path.join(img_dir, aug_img_name), aug_img)

            # Save augmented labels
            aug_lbl_name = f"aug_{aug_id}_{base}.txt"
            with open(os.path.join(lbl_dir, aug_lbl_name), "w") as f:
                f.write("\n".join(aug_lbs))

            created += 1

    print(f"   ✅ Created {created} augmented images")
    return created


def print_dataset_stats():
    """Print final dataset size per split."""
    print("\n📊 Final Dataset Statistics:")
    print("─" * 40)
    total = 0
    for split in ["train", "val", "test"]:
        img_dir = os.path.join(DATASET_PATH, "images", split)
        if os.path.exists(img_dir):
            count = len([f for f in os.listdir(img_dir)
                         if f.lower().endswith((".jpg", ".jpeg", ".png"))])
            print(f"   {split:10s}: {count:5d} images")
            total += count
    print(f"   {'TOTAL':10s}: {total:5d} images")
    print("─" * 40)


if __name__ == "__main__":
    if not DATASET_PATH:
        print("❌ Dataset not found!")
        print(f"   Expected a folder with images/train inside: {DATASETS_DIR}")
        print("   Run script 1 first: python ml/scripts/1_download_dataset.py")
        exit(1)

    print(f"\n📂 Dataset found at: {DATASET_PATH}")

    # Augment only the training split (val/test stay clean)
    augment_split("train")

    print_dataset_stats()

    print("\n" + "=" * 60)
    print("Script 2 complete. Now run: python ml/scripts/3_train.py")
    print("=" * 60)
