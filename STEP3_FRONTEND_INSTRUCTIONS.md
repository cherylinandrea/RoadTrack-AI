# STEP 3 — Next.js Frontend Dashboard
# RoadSense AI — Beginner-Friendly Guide
# =========================================
# Estimated time: 20–30 minutes

---

## ⚠️ IMPORTANT SECURITY NOTE — READ FIRST

Your uploaded .env file contains a LIVE Roboflow API key in plain text:
  ROBOFLOW_API_KEY=iMNkUXGGf77PyLtuyy8u

DO THESE TWO THINGS RIGHT NOW:
  1. Go to https://roboflow.com → Settings → API
     → Click "Regenerate Key" to invalidate the exposed key
  2. Add .env to your .gitignore so it is never committed to GitHub
     (It is already in .gitignore from Step 1 — verify with: git status)

Never paste API keys in chat messages or screenshots.

---

## WHAT THIS STEP BUILDS

A full government-grade web dashboard with:
  ✅ Sidebar navigation (6 pages)
  ✅ Overview page — KPI cards + charts
  ✅ Live Map — Leaflet map with colored defect markers
  ✅ Road Analytics — trend charts + class breakdown
  ✅ Maintenance Queue — ranked repair table with filters
  ✅ Emergency Routing — ambulance route planner
  ✅ Citizen Reports — crowd-sourced submissions
  ✅ Public Report Page — /report (for citizens to upload)

---

## ALSO FIXED IN THIS STEP

Your dataset has 7 classes (not 5 as originally planned).
The following backend files were updated to match your data.yaml:
  - backend/app/services/yolo_service.py  (CLASS_NAMES now has 7 entries)
  - backend/app/services/severity.py      (scoring for all 7 classes)

New class list:
  0: alligator_cracking
  1: edge_cracking
  2: longitudinal_cracking
  3: patching
  4: pothole
  5: rutting
  6: transverse_cracking

You MUST copy the updated service files to your project (they're in the ZIP).

---

## PART A — Copy Files to Your Project

1. Extract the ZIP provided
2. Merge these folders into your existing project:
   
   FROM ZIP → TO YOUR PROJECT:
   
   frontend/                → C:\Projects\roadsense-ai\frontend\
   backend/app/services/    → C:\Projects\roadsense-ai\backend\app\services\
                              (overwrites yolo_service.py and severity.py)

Your final frontend structure should look like:
  C:\Projects\roadsense-ai\frontend\
    ├── src\
    │   ├── app\
    │   │   ├── layout.tsx
    │   │   ├── page.tsx            ← redirects to /dashboard
    │   │   ├── globals.css
    │   │   ├── dashboard\
    │   │   │   ├── layout.tsx      ← sidebar wrapper
    │   │   │   ├── page.tsx        ← overview
    │   │   │   ├── map\page.tsx    ← live map
    │   │   │   ├── analytics\page.tsx
    │   │   │   ├── maintenance\page.tsx
    │   │   │   ├── emergency\page.tsx
    │   │   │   └── reports\page.tsx
    │   │   └── report\page.tsx     ← citizen reporting (public)
    │   ├── components\
    │   │   ├── layout\             ← Sidebar, TopBar
    │   │   ├── charts\             ← DefectDonut, TrendLine
    │   │   ├── map\                ← DamageMap (Leaflet)
    │   │   └── ui\                 ← StatCard, SeverityBadge, LoadingSpinner
    │   └── lib\
    │       └── api.ts              ← all API calls in one file
    ├── .env.local
    ├── package.json
    ├── next.config.js
    ├── tailwind.config.js
    └── tsconfig.json

---

## PART B — Install Node.js Dependencies

1. Open VS Code Terminal
2. Navigate to the frontend folder:
   cd C:\Projects\roadsense-ai\frontend

3. Install all packages:
   npm install

   This downloads React, Next.js, Leaflet, Recharts, etc.
   Takes 2–3 minutes. You'll see a node_modules/ folder appear.

   ✅ Success looks like: "added 847 packages in 45s"
   ❌ If you see errors: try: npm install --legacy-peer-deps

---

## PART C — Start the Frontend Server

1. Make sure your backend is still running:
   - Open a SECOND terminal in VS Code (Terminal → New Terminal)
   - In one terminal: your FastAPI backend (from Step 1)
   - In another terminal: the Next.js frontend

2. Start Next.js:
   cd C:\Projects\roadsense-ai\frontend
   npm run dev

3. Wait for this output:
   ✓ Ready in 2.3s
   - Local:   http://localhost:3000

4. Open your browser: http://localhost:3000

   You will be automatically redirected to: http://localhost:3000/dashboard

---

## PART D — What You Should See

### Dashboard Overview (http://localhost:3000/dashboard)
  - 8 KPI stat cards (Total Defects, Critical, Today, Health Score, etc.)
  - Line chart — defect trend (empty if no data yet)
  - Donut chart — defect types
  - Table — top damaged roads

  ⚠️ If all values show 0: That's NORMAL. You haven't uploaded any
  road images yet. The dashboard will populate once you detect defects.

### Live Map (http://localhost:3000/dashboard/map)
  - Dark Leaflet map centered on Madurai
  - Filter bar (All / 20+ / 40+ / 60+ / Critical+)
  - Click any marker → side panel shows defect details

  ⚠️ Map shows blank because no defects in database yet.

### Emergency Routing (http://localhost:3000/dashboard/emergency)
  - Click a Quick Route preset (GH → Apollo)
  - Click "Compute Emergency Route"
  - See three route options: Fastest / Safest / Balanced

### Citizen Report (http://localhost:3000/report)
  - This is the PUBLIC page for citizens
  - Upload a road photo → AI classifies it → appears on map

---

## PART E — Populate the Dashboard with Real Data

Now you need to upload some road images to see the dashboard fill up.

### Method 1: Via Swagger UI (Easiest)
  1. Go to: http://localhost:8000/docs
  2. Click: POST /api/v1/detect
  3. Click "Try it out"
  4. Fill in:
     image: (upload any road/pothole photo from your phone or Google)
     lat:   9.9252
     lng:   78.1198
     road_class: urban_arterial
  5. Click Execute
  6. Refresh your dashboard — you'll see the defect count increase!

  Repeat with 5–10 different road photos. Place them at slightly
  different lat/lng values (9.9252, 9.9260, 9.9270, etc.) so they
  spread across the map.

### Method 2: Citizen Report Form
  1. Go to: http://localhost:3000/report
  2. Upload a photo → click "Use My Current Location"
  3. Click Submit
  4. Go back to dashboard → see it update

### Test Images to Download
  Search Google Images for:
  - "pothole India road"
  - "road crack Tamil Nadu"
  - "alligator cracking road"
  Download 10 images and upload them one by one via /api/v1/detect

---

## PART F — Verify Everything Works

Checklist:
  ✅ http://localhost:3000/dashboard shows KPI cards
  ✅ After uploading images, total_defects > 0
  ✅ http://localhost:3000/dashboard/map shows markers
  ✅ Clicking a marker shows the side panel with details
  ✅ http://localhost:3000/dashboard/maintenance shows defect table
  ✅ http://localhost:3000/dashboard/emergency computes a route
  ✅ http://localhost:3000/report submits a citizen report

---

## TROUBLESHOOTING

Problem: "Cannot find module 'leaflet'"
→ Run: npm install leaflet react-leaflet @types/leaflet

Problem: Leaflet map shows broken/grey tiles
→ Add this to frontend/src/app/globals.css:
  @import "leaflet/dist/leaflet.css";
  (Already included in the provided globals.css)

Problem: "Window is not defined" error
→ This is a Leaflet + Next.js SSR issue.
→ The DamageMap component is already wrapped with dynamic() + ssr:false
→ If you see this: make sure you haven't changed the import in map/page.tsx

Problem: API calls fail / dashboard shows 0
→ Is your FastAPI backend running? Check the OTHER terminal shows uvicorn
→ Open http://localhost:8000/health — should return {"status":"ok"}
→ If CORS error: check that http://localhost:3000 is in backend/app/main.py
  allow_origins list (it is, by default)

Problem: "npm install" fails
→ Try: npm install --legacy-peer-deps
→ Or: npm install --force

Problem: Port 3000 already in use
→ Kill the existing process: npx kill-port 3000
→ Or use a different port: npm run dev -- --port 3001

---

## RUNNING BOTH SERVERS (Summary)

Open TWO terminals in VS Code:

Terminal 1 (Backend):
  cd C:\Projects\roadsense-ai\backend
  venv\Scripts\activate
  uvicorn app.main:app --reload --port 8000

Terminal 2 (Frontend):
  cd C:\Projects\roadsense-ai\frontend
  npm run dev

Then open: http://localhost:3000

---

## WHAT'S NEXT

Once your dashboard is live and you can see defects on the map after
uploading images, you have a working MVP!

Tell me when ready and I'll give you:
STEP 4 — Demo Preparation & Hackathon Presentation
  - How to present the live demo in 5 minutes
  - Seed data script (auto-fill map with realistic test defects)
  - Architecture slide talking points
  - Judge Q&A preparation

