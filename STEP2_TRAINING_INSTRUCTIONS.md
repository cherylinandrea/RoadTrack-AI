# STEP 2 — YOLOv11 Model Training Instructions
# RoadSense AI — Beginner-Friendly Guide
# =============================================
# Read everything before starting.
# Estimated total time: 2–3 hours (most of it is waiting for training)

---

## WHAT THIS STEP DOES

Trains an AI model that can look at a road photo and identify:
  ✅ Potholes
  ✅ Longitudinal cracks (parallel to road)
  ✅ Transverse cracks (crossing the road)
  ✅ Alligator cracks (interconnected web of cracks)
  ✅ Surface wear / raveling

The model is called YOLOv11 — it runs in real time and can detect
multiple defects in a single image in milliseconds.

---

## IMPORTANT DECISION: CPU vs GPU Training

Training an AI model requires heavy computation.

  ❌ Training on CPU (your laptop processor):
     - Takes 6–12 hours for 50 epochs
     - Not recommended for hackathon
     - Use only as last resort

  ✅ Training on Google Colab (FREE, no signup needed for basic):
     - Free T4 GPU provided
     - Takes 1–2 hours for 100 epochs
     - RECOMMENDED for most students
     - Requires Google account

  ✅ Training locally with Nvidia GPU:
     - RTX 2060 or better recommended
     - Takes 30–45 minutes for 100 epochs
     - Fastest option if available

👉 RECOMMENDATION: Use Google Colab unless you have an Nvidia GPU.

---

## PART A — Get Your Dataset (Roboflow)

We use RDD2022 — the world's largest road damage dataset with
47,000+ images from India, Japan, and the USA.

### Step A1: Create a Free Roboflow Account

1. Go to: https://roboflow.com
2. Click "Sign Up" → Sign up with Google (free, takes 30 seconds)
3. Skip the "Create Project" step for now

### Step A2: Get Your API Key

1. After logging in, click your profile picture (top right)
2. Click "Settings"
3. Click "Roboflow API" in the left menu
4. Copy the "Private API Key" shown on screen
   ⚠️ Keep this key private — don't share it publicly

### Step A3: Download the Dataset

Option 1 — Download via Script (Recommended):

  1. Open VS Code Terminal
  2. Make sure venv is active:
     cd C:\Projects\roadsense-ai\backend
     venv\Scripts\activate

  3. Run the download script:
     python ml/scripts/1_download_dataset.py

  4. When prompted: "Paste your Roboflow API key:"
     → Paste the key you copied in Step A2

  5. Wait for download (~1.5GB, takes 5–10 minutes)

  6. When done, you'll see:
     ✅ Dataset downloaded to: backend/ml/datasets/...

Option 2 — Download Manually from Browser:

  1. Go to:
     https://universe.roboflow.com/university-of-warwick/road-damage-detection-uewpz
  2. Click "Download Dataset"
  3. Choose format: "YOLOv8" (works with YOLOv11 too)
  4. Click "Download zip to computer"
  5. Extract the ZIP to: C:\Projects\roadsense-ai\backend\ml\datasets\road_damage\
  6. The folder should contain: images/ and labels/ subfolders

### Step A4: Verify Your Dataset

After downloading, check this structure exists:
  backend/ml/datasets/road_damage/
    ├── images/
    │   ├── train/    ← training images (most of them)
    │   ├── valid/    ← validation images
    │   └── test/     ← test images
    ├── labels/
    │   ├── train/    ← .txt files with bounding boxes
    │   ├── valid/
    │   └── test/
    └── data.yaml     ← dataset configuration

---

## PART B — Augment Your Dataset (Optional but Recommended)

Augmentation creates extra training images by modifying the originals
(flipping, brightening, blurring etc.). This improves accuracy.

Run:
  python ml/scripts/2_augment.py

You'll see:
  🔄 Augmenting train split: 800 original images
  ✅ Created 2400 augmented images
  
  📊 Final Dataset Statistics:
    train     : 3200 images
    val       :  800 images
    test      :  400 images

---

## PART C — CHOOSE YOUR TRAINING METHOD

### METHOD 1: Google Colab (RECOMMENDED for most students)

Step C1: Open Google Colab
  1. Go to: https://colab.research.google.com
  2. Click "New Notebook"

Step C2: Enable Free GPU
  1. Click "Runtime" in the top menu
  2. Click "Change Runtime Type"
  3. Under "Hardware Accelerator" → select "T4 GPU"
  4. Click "Save"
  You should see "T4" in the top right corner of the page.

Step C3: Upload Your Dataset
  1. On the left sidebar, click the Folder icon (Files)
  2. Click the Upload icon
  3. Upload your entire dataset as a ZIP:
     - On your PC: right-click backend/ml/datasets/road_damage → Send to → Zip
     - Upload the ZIP to Colab
  4. In Colab, run this to unzip:

     !unzip road_damage.zip -d /content/dataset

Step C4: Run Training Cells
  Open the file: backend/ml/scripts/colab_training.py
  
  Copy each cell (marked with # ─── CELL 1, CELL 2, etc.) into
  separate Colab cells and run them in order.
  
  OR — do it the quick way:
  
  Paste this into a Colab cell and run:

  !pip install ultralytics roboflow -q
  from roboflow import Roboflow
  rf = Roboflow(api_key="YOUR_API_KEY")
  project = rf.workspace("university-of-warwick").project("road-damage-detection-uewpz")
  dataset = project.version(4).download("yolov8")

  from ultralytics import YOLO
  model = YOLO("yolo11m.pt")
  model.train(
      data=dataset.location + "/data.yaml",
      epochs=100,
      imgsz=640,
      batch=32,
      device=0,
      project="/content/runs",
      name="roadsense_v1"
  )

Step C5: Download Trained Model
  After training completes, run this in Colab:

  from google.colab import files
  files.download("/content/runs/roadsense_v1/weights/best.pt")

  This will download best.pt to your browser Downloads folder.

Step C6: Move Model to Project
  Move the downloaded best.pt to:
  C:\Projects\roadsense-ai\backend\ml\models\yolo11_road.pt

  (Rename it from best.pt to yolo11_road.pt)

---

### METHOD 2: Local Training (Only if you have Nvidia GPU)

Step C1: Check if you have a compatible GPU
  Open VS Code terminal and run:
  python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'No GPU')"

  ✅ If it says: True   RTX 3060 Ti  → You can train locally
  ❌ If it says: False  No GPU       → Use Google Colab instead

Step C2: Install CUDA (if not already installed)
  1. Go to: https://developer.nvidia.com/cuda-downloads
  2. Select: Windows → x86_64 → 11 → exe (local)
  3. Download and install (~3GB)
  4. Restart your PC after installation

Step C3: Run Training
  cd C:\Projects\roadsense-ai\backend
  venv\Scripts\activate
  python ml/scripts/3_train.py

  You'll be asked: "Start training? (y/n)"
  Type "y" and press Enter.

  Watch the output — you'll see metrics updating each epoch:
    Epoch 1/50:  box_loss=2.34  cls_loss=3.12  mAP50=0.023
    Epoch 10/50: box_loss=1.45  cls_loss=1.89  mAP50=0.412
    Epoch 50/50: box_loss=0.89  cls_loss=0.92  mAP50=0.741 ← target!

---

## PART D — Evaluate Your Model

After training, run the evaluation script:
  cd C:\Projects\roadsense-ai\backend
  venv\Scripts\activate
  python ml/scripts/4_evaluate.py

This will:
  1. Run the model on test images it's never seen before
  2. Show accuracy metrics
  3. Save visual examples to: backend/ml/evaluation_results/

Open the evaluation_results/ folder in VS Code to see images
with colored bounding boxes drawn around detected defects!

### Understanding Your Results

  mAP@0.50 > 0.70 → ✅ Excellent (ready for demo)
  mAP@0.50 > 0.50 → ⚠️ Acceptable (works but could improve)
  mAP@0.50 < 0.50 → ❌ Needs more data or more training

---

## PART E — Export Model for Production

Export to ONNX format (faster for production use):
  python ml/scripts/5_export.py

---

## PART F — Connect Model to Backend

After training, update your backend to use the trained model:

1. Open: C:\Projects\roadsense-ai\backend\.env

2. Change this line:
   YOLO_MODEL_PATH=yolo11m.pt

   To this:
   YOLO_MODEL_PATH=ml/models/yolo11_road.pt

3. Restart the backend server:
   (In VS Code terminal, press Ctrl+C to stop, then:)
   uvicorn app.main:app --reload --port 8000

4. Test it at http://localhost:8000/docs:
   → Click POST /api/v1/detect
   → Click "Try it out"
   → Upload a road photo from your phone or Google Images
   → Click Execute
   → You'll see the AI results in JSON!

---

## WHAT GOOD OUTPUT LOOKS LIKE

When you POST an image to /api/v1/detect, you should see:

{
  "status": "success",
  "total_defects": 2,
  "detections": [
    {
      "class": "pothole",
      "confidence": 0.87,
      "severity_score": 73.4,
      "severity_label": "High",
      "severity_color": "#EA580C",
      "bbox": { "x1": 142, "y1": 89, "x2": 298, "y2": 210 }
    },
    {
      "class": "longitudinal_crack",
      "confidence": 0.64,
      "severity_score": 48.2,
      "severity_label": "Moderate",
      ...
    }
  ]
}

---

## GETTING REAL ROAD IMAGES FOR TESTING

Best sources for testing images during hackathon:
  1. Take photos of roads near your college with your phone
  2. Google Maps Street View → screenshot bad roads
  3. Search: "pothole India road" on Google Images
  4. The RDD2022 dataset test images (in your datasets folder)

---

## TROUBLESHOOTING

Problem: "CUDA out of memory"
→ Reduce batch size in 3_train.py: change "batch": 16 to "batch": 8

Problem: "dataset not found" during training
→ Check the path in data.yaml matches your actual folder
→ Open data.yaml and verify the 'path' field is correct

Problem: "no module named ultralytics"
→ Make sure venv is active: venv\Scripts\activate
→ Then: pip install ultralytics

Problem: Google Colab disconnects during training
→ Colab free tier disconnects after 90 minutes of inactivity
→ Click the screen periodically to prevent disconnection
→ Or upgrade to Colab Pro ($10/month) for guaranteed longer sessions

Problem: mAP is very low (< 0.3)
→ Your dataset may not match the class names in data.yaml
→ Open data.yaml and check: names list matches CLASS_NAMES in yolo_service.py
→ Both must be in the same order!

---

## SUMMARY OF FILES CREATED

  backend/ml/scripts/
    1_download_dataset.py   ← downloads RDD2022 from Roboflow
    2_augment.py            ← creates extra training images
    3_train.py              ← trains YOLOv11 on your dataset
    4_evaluate.py           ← tests accuracy, saves visual results
    5_export.py             ← exports trained model to ONNX
    colab_training.py       ← Google Colab version of training

  backend/ml/models/        ← your trained model goes here
    yolo11_road.pt          ← after training is done

  backend/ml/evaluation_results/  ← visual predictions go here
    prediction_01.jpg
    prediction_02.jpg
    ...

---

## NEXT STEP

Once you can see detections in the Swagger UI at:
http://localhost:8000/docs → POST /api/v1/detect

Tell me and I will give you:
STEP 3 — Building the Next.js Frontend Dashboard
(The visual map, charts, and government dashboard)

