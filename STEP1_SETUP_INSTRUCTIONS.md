# STEP 1 — Project Setup Instructions
# RoadSense AI — Beginner-Friendly Guide
# =========================================
# Read this top to bottom. Do every step in order.
# Estimated time: 30–45 minutes

---

## WHAT THIS STEP DOES
Sets up your entire project on your Windows PC:
- Creates the folder structure
- Installs Docker Desktop (runs your database automatically)
- Gets the backend code ready to run

---

## PART A — Install Docker Desktop (Skip if already installed)

Docker is a tool that runs software in isolated containers.
We use it to run PostgreSQL (database) without installing it manually.

1. Go to: https://www.docker.com/products/docker-desktop/
2. Click "Download for Windows"
3. Run the installer — accept all defaults
4. After install, RESTART your computer
5. Open Docker Desktop from the Start menu
6. Wait until the whale icon in the taskbar shows "Docker Desktop is running"

⚠️ IMPORTANT: Docker must be running before you proceed.

---

## PART B — Download the Project Files

1. Download the ZIP file of the project (provided by your mentor / Claude)
2. Extract it to: C:\Projects\roadsense-ai
   (Create the C:\Projects folder if it doesn't exist)

OR if using Git:
   Open PowerShell and run:
   git clone <your-repo-url> C:\Projects\roadsense-ai

---

## PART C — Open in VS Code

1. Open VS Code
2. File → Open Folder → Select C:\Projects\roadsense-ai
3. You should see this folder structure on the left:

   roadsense-ai/
   ├── backend/
   │   ├── app/
   │   │   ├── api/
   │   │   ├── models/
  │   │   ├── services/
   │   │   ├── database.py
   │   │   └── main.py
   │   ├── requirements.txt
   │   └── Dockerfile
   ├── scripts/
   │   └── init.sql
   ├── docker-compose.yml
   └── .env.example

---

## PART D — Create Your Environment File

1. In VS Code, look for the file: .env.example
2. Right-click it → "Copy"
3. Right-click in the same folder → "Paste"
4. Rename the copy to: backend/.env
   (Move it inside the backend/ folder)

The .env file tells the backend where the database is.
It should look like this:

   DATABASE_URL=postgresql://roadsense:roadsense123@localhost:5432/roadsense
   REDIS_URL=redis://localhost:6379/0
   SECRET_KEY=change_this_to_a_random_string_in_production
   UPLOAD_DIR=./uploads
   YOLO_MODEL_PATH=yolo11m.pt

⚠️ Do NOT change these values yet. Use exactly as shown.

---

## PART E — Start the Database with Docker

1. Open a Terminal in VS Code:
   - Press Ctrl + ` (backtick key, top-left of keyboard)
   - OR go to Terminal → New Terminal

2. Make sure you're in the roadsense-ai folder:
   cd C:\Projects\roadsense-ai

3. Start the database and Redis containers:
   docker-compose up -d db redis

   -d means "run in background" (detached mode)

4. Wait 30 seconds, then check it's running:
   docker ps

   You should see two containers listed:
   - roadsense_db     (PostgreSQL + PostGIS)
   - roadsense_redis  (Redis cache)

   ✅ If you see them listed = database is running!
   ❌ If you see nothing = Docker isn't running. Open Docker Desktop first.

5. Test the database connection:
   docker exec -it roadsense_db psql -U roadsense -d roadsense -c "SELECT PostGIS_Version();"

   You should see something like: "3.3 USE_GEOS=1 ..."
   This confirms PostGIS is working.

---

## PART F — Set Up Python Virtual Environment

A virtual environment keeps this project's Python packages separate
from other projects on your PC.

1. In your VS Code terminal, navigate to backend:
   cd C:\Projects\roadsense-ai\backend

2. Create a virtual environment:
   python -m venv venv

3. Activate it:
   venv\Scripts\activate

   You should see (venv) appear at the start of your terminal line.
   This means the virtual environment is active.

4. Install all Python packages:
   pip install -r requirements.txt

   ⏳ This will take 5–10 minutes. It downloads:
   - FastAPI (web framework)
   - SQLAlchemy (database ORM)
   - Ultralytics / YOLOv11 (AI model)
   - OpenCV (image processing)
   - And more...

   ✅ When done, you'll see: Successfully installed ...

---

## PART G — Run the Backend Server

1. Make sure you're in the backend folder with venv active:
   cd C:\Projects\roadsense-ai\backend
   venv\Scripts\activate

2. Start the FastAPI server:
   uvicorn app.main:app --reload --port 8000

3. You should see:
   🚀 RoadSense AI Backend starting...
   ✅ PostgreSQL + PostGIS connected: 3.3 ...
   ✅ Backend ready at http://localhost:8000
   📖 API docs at  http://localhost:8000/docs

4. Open your browser and go to:
   http://localhost:8000/docs

   You should see the Swagger UI — a beautiful interactive API documentation page.
   This means your backend is working!

---

## PART H — Test the API

In the Swagger UI at http://localhost:8000/docs:

1. Click on GET /health
2. Click "Try it out"
3. Click "Execute"
4. You should see: {"status": "ok", "service": "RoadSense AI Backend"}

5. Click on GET /api/v1/defects
6. Click "Try it out" → "Execute"
7. You should see: {"total": 0, "defects": []}
   (Empty because we haven't detected anything yet)

✅ If all responses return successfully = STEP 1 COMPLETE!

---

## TROUBLESHOOTING

Problem: "docker: command not found"
→ Docker Desktop is not installed or not running. Start Docker Desktop first.

Problem: "port 5432 already in use"
→ You have another PostgreSQL running. Stop it:
   In Docker: docker-compose down
   Restart: docker-compose up -d db redis

Problem: "pip install fails on psycopg2"
→ Run: pip install psycopg2-binary (not psycopg2)
→ Already in requirements.txt as psycopg2-binary, should work.

Problem: "ModuleNotFoundError: No module named 'app'"
→ Make sure you're inside the backend/ folder when running uvicorn.
→ cd C:\Projects\roadsense-ai\backend

Problem: "Cannot connect to database"
→ Make sure Docker containers are running: docker ps
→ Make sure .env file exists in backend/ folder

---

## WHAT YOU'VE BUILT SO FAR

✅ PostgreSQL database with PostGIS (spatial queries)
✅ FastAPI backend server
✅ 6 API endpoints ready:
   - POST /api/v1/detect         (upload image → AI detects damage)
   - GET  /api/v1/defects        (list all defects)
   - GET  /api/v1/geojson        (map data for Leaflet)
   - GET  /api/v1/heatmap        (heatmap data)
   - POST /api/v1/reports        (citizen report)
   - POST /api/v1/route          (emergency routing)
   - GET  /api/v1/dashboard/*    (dashboard KPIs)

NEXT: Step 2 — Training the YOLOv11 AI Model

