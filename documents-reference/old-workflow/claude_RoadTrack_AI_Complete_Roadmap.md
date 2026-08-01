# RoadSense AI — Complete Production Roadmap
### AI-Powered Real-Time Road Damage Detection & Maintenance Platform
> Hackathon → Startup Blueprint | 3rd-Year Engineering Team

---

## 1. PROJECT VISION

### System Overview

**RoadSense AI** is an end-to-end intelligent road health management platform that combines computer vision, geospatial intelligence, predictive analytics, and emergency routing into a single operational system used by governments, maintenance crews, citizens, and emergency services.

It is NOT a pothole detector. It is a **city-scale road infrastructure intelligence system** that:
- Detects and classifies road damage in real time from vehicle-mounted cameras, drones, or citizen uploads
- Assigns AI-computed severity scores to every defect
- Predicts road deterioration 30 days ahead using environmental and traffic data
- Optimizes emergency vehicle routing around damaged roads
- Gives government decision-makers a live command-and-control dashboard

### User Flow: Road Inspection → Maintenance Action

```
[Data Capture]
   Vehicle camera / Drone / Citizen phone
         ↓
[AI Detection Engine]
   YOLOv11 detects defect type + bounding box
         ↓
[Severity Scoring Engine]
   Composite score 0–100 computed
         ↓
[Geospatial Layer]
   GPS tag + timestamp → PostGIS database
         ↓
[Prediction Engine]
   30-day deterioration forecast generated
         ↓
[Government Dashboard]
   Priority queue surfaced to maintenance planners
         ↓
[Work Order Generation]
   Maintenance team dispatched
         ↓
[Resolution Tracking]
   Re-inspection confirms fix → database updated
```

### Stakeholder Roles

| Stakeholder | How They Use RoadSense AI |
|---|---|
| **Government Authorities** | Dashboard for budget allocation, maintenance prioritization, SLA tracking |
| **Maintenance Teams** | Mobile app with job queue, navigation to damage sites, photo upload for closure |
| **Citizens** | Mobile app to report potholes with photo/video; track report status |
| **Emergency Services** | Real-time damage-aware route suggestions that avoid high-severity zones |
| **City Planners** | Deterioration forecasts for long-term road resurfacing budget planning |

---

## 2. SYSTEM ARCHITECTURE

### End-to-End Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    DATA COLLECTION LAYER                     │
│  [Vehicle Dashcam] [Drone Feed] [Citizen App] [IoT Sensors] │
│       ↓ Video/Image Stream         ↓ REST Upload            │
└────────────────────┬───────────────────────────┬────────────┘
                     ↓                           ↓
┌────────────────────▼───────────────────────────▼────────────┐
│                  INGESTION & STREAMING LAYER                 │
│         Apache Kafka / AWS Kinesis (real-time queue)         │
│         FFmpeg for video frame extraction                    │
└────────────────────┬────────────────────────────────────────┘
                     ↓
┌────────────────────▼────────────────────────────────────────┐
│                   AI DETECTION LAYER                        │
│   YOLOv11 Object Detection (PyTorch, ONNX runtime)          │
│   Defect Classes: Pothole | L-Crack | T-Crack |             │
│                   Alligator Crack | Surface Wear            │
│   Output: class, confidence, bounding box, frame metadata   │
└────────────────────┬────────────────────────────────────────┘
                     ↓
┌────────────────────▼────────────────────────────────────────┐
│                 SEVERITY SCORING ENGINE                      │
│   Rule + ML hybrid scorer (0–100 scale)                     │
│   Inputs: bbox area, class, road type, traffic, history     │
└────────────────────┬────────────────────────────────────────┘
                     ↓
┌────────────────────▼────────────────────────────────────────┐
│                  GEOSPATIAL LAYER                            │
│   PostGIS + GPS tagging + GeoJSON generation                 │
│   Heatmap aggregation + road segment health scoring          │
└────────────────────┬────────────────────────────────────────┘
                     ↓
       ┌─────────────┴────────────┐
       ↓                          ↓
┌──────▼──────────┐    ┌──────────▼───────────────────────┐
│ PREDICTION LAYER│    │    ROUTE OPTIMIZATION LAYER       │
│ XGBoost + LSTM  │    │  NetworkX + OSRM graph engine     │
│ 30-day forecast │    │  Damage-penalized Dijkstra/A*     │
└──────┬──────────┘    └──────────┬───────────────────────┘
       └──────────┬───────────────┘
                  ↓
┌─────────────────▼────────────────────────────────────────┐
│                    BACKEND API LAYER                      │
│              FastAPI (Python 3.11)                        │
│  /detect  /report  /score  /predict  /route  /dashboard  │
└─────────────────┬────────────────────────────────────────┘
                  ↓
┌─────────────────▼────────────────────────────────────────┐
│                    DATABASE LAYER                         │
│    PostgreSQL 15 + PostGIS 3.3                            │
│    Redis (cache + real-time pub/sub)                      │
│    S3 / GCS (image/video storage)                         │
└─────────────────┬────────────────────────────────────────┘
                  ↓
      ┌───────────┴────────────┐
      ↓                        ↓
┌─────▼──────────┐    ┌────────▼──────────────────────┐
│ FRONTEND DASH  │    │    MOBILE APP                 │
│ Next.js + React│    │  React Native / Flutter        │
│ Leaflet maps   │    │  Camera + GPS + upload         │
│ Recharts/D3    │    │  Maintenance team job queue    │
└────────────────┘    └───────────────────────────────┘
```

### Component Roles

**Data Collection Layer** — Captures raw video/images from dashcams (mounted in government vehicles), drones, and citizen smartphones. IoT vibration sensors can supplement visual data.

**Ingestion Layer** — Kafka decouples high-throughput video streams from the processing pipeline. FFmpeg extracts frames at 2–5 FPS for analysis.

**AI Detection Layer** — YOLOv11 model runs inference on extracted frames, returns bounding boxes with class labels and confidence scores.

**Severity Scoring Engine** — Hybrid rule + ML scorer converts raw detections into a 0–100 severity score per defect and per road segment.

**Geospatial Layer** — PostGIS stores every defect as a spatial point with GPS coordinates. Aggregation queries produce heatmaps and segment health scores.

**Prediction Layer** — Time-series model forecasts 30-day road deterioration per segment using crack density, weather, and traffic features.

**Route Optimization Layer** — Graph-based engine uses live damage data to compute damage-penalized emergency routes.

**Backend API** — FastAPI serves all data to frontends and external integrations via REST + WebSocket.

**Database** — PostgreSQL + PostGIS for spatial queries; Redis for caching dashboard KPIs; object storage for media files.

**Frontend Dashboard** — Next.js government command center with real-time maps, analytics, and work order management.

**Mobile App** — Citizen reporting + maintenance team field operations.

---

## 3. REAL-TIME ROAD DAMAGE DETECTION

### Damage Classes

| Class ID | Damage Type | Description |
|---|---|---|
| 0 | Pothole | Circular/oval depression in surface |
| 1 | Longitudinal Crack | Parallel to road direction |
| 2 | Transverse Crack | Perpendicular to road direction |
| 3 | Alligator Crack | Interconnected fatigue cracking |
| 4 | Surface Wear | Raveling, surface degradation |

### Recommended Datasets

| Dataset | Size | Notes |
|---|---|---|
| **RDD2022** (Road Damage Dataset) | 47,420 images | Best multi-class, Japan/India/US roads |
| **CRACK500** | 500 images | High-res crack segmentation |
| **Pothole-600** | 600 images | Depth-augmented pothole dataset |
| **DeepCrack** | 537 images | Fine-grained crack structure |
| **SVRDD** (India-specific) | ~10K images | Indian road conditions (highly relevant) |

**Primary recommendation: RDD2022 + SVRDD combined** — gives the best coverage for Indian road types (relevant for most hackathon judges in India).

### Model Selection: Why YOLOv11

YOLOv11 (Ultralytics, 2024) should be your backbone because:

- **Speed:** 150+ FPS on GPU; usable on edge devices with ONNX export
- **Accuracy:** Surpasses YOLOv8 on COCO mAP by ~2–3%
- **Unified architecture:** Handles detection, segmentation, and classification in one framework
- **Minimal code:** Ultralytics API reduces training to <20 lines
- **Production-ready:** ONNX, TensorRT, CoreML export out of the box

**Alternative consideration:** For crack segmentation (pixel-level), add a **YOLOv11-seg** head or use **SegFormer-B2** as a complementary model for high-severity crack mapping.

### Annotation Strategy

Use **Roboflow** for annotation (free tier sufficient for hackathon):

1. Import RDD2022 + SVRDD images
2. Annotate in YOLO format (bounding boxes per class)
3. Apply augmentations: horizontal flip, brightness ±30%, Gaussian noise, mosaic
4. Split: 70% train / 20% val / 10% test
5. Export as YOLOv8/v11 format

For cracks specifically, draw tight bounding boxes around the visible crack region, not the entire damaged zone.

### Training Pipeline

```python
# Install
pip install ultralytics

# Train
from ultralytics import YOLO

model = YOLO("yolo11m.pt")  # medium model — best accuracy/speed tradeoff

results = model.train(
    data="road_damage.yaml",    # dataset config
    epochs=100,
    imgsz=640,
    batch=16,
    lr0=0.01,
    augment=True,
    hsv_h=0.015,
    hsv_s=0.7,
    flipud=0.0,         # roads aren't upside down
    fliplr=0.5,
    mosaic=1.0,
    device=0            # GPU
)

# Export for production
model.export(format="onnx")
```

**road_damage.yaml:**
```yaml
path: ./dataset
train: images/train
val: images/val
nc: 5
names: [pothole, longitudinal_crack, transverse_crack, alligator_crack, surface_wear]
```

### Evaluation Metrics

| Metric | Target | Meaning |
|---|---|---|
| mAP@0.5 | > 0.70 | Primary detection metric |
| mAP@0.5:0.95 | > 0.45 | Strict localization quality |
| Recall | > 0.75 | Don't miss real damage |
| Precision | > 0.70 | Don't over-detect noise |
| FPS (GPU) | > 30 | Real-time requirement |

---

## 4. DAMAGE SEVERITY SCORING

### Scoring Philosophy

Every defect gets a **composite severity score S ∈ [0, 100]**. Scores above 75 trigger automatic maintenance alerts.

### Scoring Formula

```
S = w1*Size_score + w2*Class_score + w3*Traffic_score 
    + w4*Road_type_score + w5*History_score + w6*Weather_score

Where:
  w1 = 0.25  (damage size/area)
  w2 = 0.25  (damage class inherent severity)
  w3 = 0.20  (traffic volume on this road segment)
  w4 = 0.15  (road classification: highway vs local)
  w5 = 0.10  (prior complaints / repair history)
  w6 = 0.05  (rainfall in last 7 days)
```

### Per-Component Scoring

**Size Score (0–100):**
```python
def size_score(bbox_area_px, image_area_px):
    ratio = bbox_area_px / image_area_px
    # Normalize: >10% of frame = score 100
    return min(100, ratio * 1000)
```

**Class Score (inherent risk):**
| Class | Base Score |
|---|---|
| Pothole | 85 |
| Alligator Crack | 75 |
| Longitudinal Crack | 60 |
| Transverse Crack | 55 |
| Surface Wear | 35 |

**Traffic Score:**
```python
def traffic_score(vehicles_per_hour):
    # Source: HERE API or government traffic data
    if vehicles_per_hour > 10000: return 100
    elif vehicles_per_hour > 5000: return 75
    elif vehicles_per_hour > 1000: return 50
    else: return 25
```

**Road Type Score:**
| Road Classification | Multiplier |
|---|---|
| National Highway | 1.0 (highest base) |
| State Highway | 0.85 |
| Urban arterial | 0.75 |
| Local road | 0.55 |

### Severity Bands

| Score Range | Label | Action |
|---|---|---|
| 0–20 | Monitor | Log only, quarterly review |
| 21–40 | Low | Schedule within 6 months |
| 41–60 | Moderate | Schedule within 60 days |
| 61–75 | High | Schedule within 30 days |
| 76–90 | Critical | Dispatch within 7 days |
| 91–100 | Emergency | Immediate closure + repair |

---

## 5. GEOLOCATION & MAPPING

### GPS Coordinate Attachment

Each detection frame from a dashcam is tagged with GPS via:
- Phone GPS (citizen uploads — lat/lng from EXIF or app GPS)
- OBD-II GPS dongle (vehicle cameras)
- Drone GPS telemetry (paired with frame timestamp)

### Spatial Database Schema

```sql
-- Road segments (imported from OpenStreetMap via osm2pgsql)
CREATE TABLE road_segments (
    id BIGSERIAL PRIMARY KEY,
    osm_id BIGINT,
    name VARCHAR(255),
    road_class VARCHAR(50),   -- highway, arterial, local
    lanes INT,
    geometry GEOMETRY(LINESTRING, 4326),
    health_score FLOAT DEFAULT 100.0,
    last_inspected TIMESTAMP,
    last_maintained TIMESTAMP
);

-- Individual defects
CREATE TABLE defects (
    id BIGSERIAL PRIMARY KEY,
    segment_id BIGINT REFERENCES road_segments(id),
    defect_class VARCHAR(50),    -- pothole, crack_l, crack_t, etc.
    severity_score FLOAT,
    confidence FLOAT,
    bbox_area_ratio FLOAT,
    image_url TEXT,
    thumbnail_url TEXT,
    location GEOMETRY(POINT, 4326),
    detected_at TIMESTAMP DEFAULT NOW(),
    reported_by VARCHAR(50),     -- 'system', 'citizen', 'drone'
    status VARCHAR(30) DEFAULT 'open',  -- open, assigned, resolved
    resolved_at TIMESTAMP,
    INDEX USING GIST (location)
);

-- Spatial index for fast bounding-box queries
CREATE INDEX idx_defects_location ON defects USING GIST(location);
CREATE INDEX idx_defects_severity ON defects(severity_score DESC);
```

### GeoJSON Structure

```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "Point",
        "coordinates": [78.1198, 9.9252]
      },
      "properties": {
        "id": "DEF-00123",
        "class": "pothole",
        "severity": 82.4,
        "confidence": 0.91,
        "detected_at": "2025-06-22T14:32:00Z",
        "image_url": "https://storage.../defect-00123.jpg",
        "status": "open",
        "road_segment": "Anna Nagar Main Road",
        "road_class": "urban_arterial"
      }
    }
  ]
}
```

### Heatmap Design

Use **H3 hexagonal binning** (Uber's library) at resolution 9 (~175m cells) to aggregate defect density:

```python
import h3
from collections import defaultdict

def generate_heatmap(defects):
    cell_scores = defaultdict(list)
    for d in defects:
        cell = h3.geo_to_h3(d.lat, d.lng, resolution=9)
        cell_scores[cell].append(d.severity_score)
    
    return [
        {
            "cell": cell,
            "lat_lng": h3.h3_to_geo(cell),
            "avg_severity": sum(scores)/len(scores),
            "defect_count": len(scores)
        }
        for cell, scores in cell_scores.items()
    ]
```

### Mapping Technologies

| Tool | Role |
|---|---|
| **Leaflet.js** | Primary map rendering (lightweight, free) |
| **Mapbox GL JS** | 3D road visualization (free tier sufficient) |
| **OpenStreetMap** | Base map tiles (free) |
| **PostGIS** | Spatial queries and geometry operations |
| **H3** | Hexagonal heatmap binning |
| **Turf.js** | Client-side spatial analysis |

---

## 6. FEATURE #1 — ROAD DETERIORATION PREDICTION

### Architecture Overview

```
[Input Features] → [Feature Engineering] → [ML Model] → [30-day Forecast]
      ↓                                         ↓
  Per road segment                      Per road segment:
  - Crack density (cracks/km)           - Deterioration score
  - Pothole count                       - Risk category (Low/Med/High/Critical)
  - Rainfall (7d, 30d rolling)          - Days to critical failure
  - Traffic volume (AADT)               - Maintenance urgency flag
  - Road age (years)
  - Last maintenance date
  - Surface material
  - Historical severity trend
```

### Feature Engineering

```python
import pandas as pd
import numpy as np

def engineer_features(df):
    # Crack density per km of road
    df['crack_density'] = df['total_crack_count'] / df['segment_length_km']
    
    # Severity acceleration (is it getting worse faster?)
    df['severity_velocity'] = df['current_severity'] - df['severity_30d_ago']
    df['severity_acceleration'] = df['severity_velocity'] - df['velocity_30d_ago']
    
    # Days since last maintenance (decay function)
    df['maintenance_decay'] = np.exp(-df['days_since_maintenance'] / 365)
    
    # Rainfall impact (potholes worsen dramatically after rain)
    df['rain_damage_index'] = df['rainfall_7d'] * df['crack_density'] * 0.1
    
    # Composite deterioration pressure
    df['deterioration_pressure'] = (
        0.3 * df['crack_density_normalized'] +
        0.25 * df['traffic_load_normalized'] +
        0.2 * df['rain_damage_index'] +
        0.15 * df['road_age_normalized'] +
        0.1 * (1 - df['maintenance_decay'])
    )
    
    return df
```

### Model Recommendation

**Primary model: XGBoost Regressor (hackathon phase)**

XGBoost is ideal because:
- Handles tabular time-series features well
- Fast training (<5 minutes on small datasets)
- Interpretable feature importances (critical for government trust)
- Robust to missing data

```python
import xgboost as xgb
from sklearn.model_selection import TimeSeriesSplit

model = xgb.XGBRegressor(
    n_estimators=500,
    max_depth=6,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    objective='reg:squarederror',
    eval_metric='rmse'
)

# Time-series cross validation (no data leakage)
tscv = TimeSeriesSplit(n_splits=5)
```

**Advanced model (post-hackathon): Temporal Fusion Transformer (TFT)**

TFT is superior for multi-step time-series forecasting with:
- Known future inputs (planned rainfall, scheduled events)
- Interpretable attention weights per feature
- Multi-horizon output (day 7, 14, 21, 30 forecasts)

```python
from pytorch_forecasting import TemporalFusionTransformer, TimeSeriesDataSet

# TFT handles variable-length history + future covariates natively
dataset = TimeSeriesDataSet(
    df,
    time_idx="time_idx",
    target="deterioration_score",
    group_ids=["segment_id"],
    min_encoder_length=30,     # 30 days of history
    max_encoder_length=90,
    min_prediction_length=1,
    max_prediction_length=30,  # predict 30 days ahead
    static_categoricals=["road_class", "surface_material"],
    time_varying_known_reals=["rainfall_forecast", "holiday_flag"],
    time_varying_unknown_reals=["crack_density", "pothole_count", "traffic_volume"]
)
```

### Dataset Design

Since labeled ground-truth deterioration data is scarce, use a **synthetic + transfer** approach:

1. **Synthetic generation:** Use physical deterioration models (AASHTO pavement degradation curves) to simulate 5-year road histories at 50+ synthetic road segments
2. **Real anchoring:** Use RDD2022 timestamps + India PMGSY road maintenance records to calibrate
3. **Target variable:** Compute future severity score from current + simulated environmental exposure

### Evaluation Metrics

| Metric | Target |
|---|---|
| RMSE (deterioration score) | < 8 points |
| MAE | < 5 points |
| MAPE | < 12% |
| Risk category accuracy | > 80% |
| Maintenance urgency precision | > 85% |

---

## 7. FEATURE #2 — EMERGENCY VEHICLE ROUTE OPTIMIZATION

### Problem Statement

Standard navigation (Google Maps, OSRM) ignores road damage. A 70-severity pothole zone that is "faster" may damage an ambulance or cause delay. RoadSense AI computes routes that balance speed and road quality.

### Route Planning Engine

**Graph construction using OpenStreetMap + damage overlay:**

```python
import networkx as nx
import osmnx as ox

def build_damage_aware_graph(city_name, defects):
    # Download road network from OSM
    G = ox.graph_from_place(city_name, network_type='drive')
    
    # Add damage penalties to edges
    for u, v, data in G.edges(data=True):
        segment_id = data.get('osmid')
        damage_score = get_segment_damage_score(segment_id, defects)
        
        # Compute effective travel time with damage penalty
        base_time = data['length'] / (data.get('speed_kph', 50) / 3.6)
        penalty_multiplier = 1 + (damage_score / 100) * 2.0  # up to 3x slower
        
        data['travel_time'] = base_time
        data['penalized_time'] = base_time * penalty_multiplier
        data['damage_score'] = damage_score
    
    return G
```

### Route Variants

```python
def compute_emergency_routes(G, origin, destination, alpha=0.5):
    """
    alpha=0.0 → pure fastest (ignores damage)
    alpha=1.0 → pure safest (maximum damage avoidance)
    alpha=0.5 → balanced
    """
    
    # Fastest route (standard Dijkstra on travel_time)
    fastest = nx.shortest_path(G, origin, destination, weight='travel_time')
    
    # Safest route (Dijkstra on penalized_time)
    safest = nx.shortest_path(G, origin, destination, weight='penalized_time')
    
    # Balanced route (weighted combination)
    for u, v, data in G.edges(data=True):
        data['balanced_weight'] = (
            (1 - alpha) * data['travel_time'] + 
            alpha * data['penalized_time']
        )
    balanced = nx.shortest_path(G, origin, destination, weight='balanced_weight')
    
    return {
        "fastest": route_to_geojson(G, fastest),
        "safest": route_to_geojson(G, safest),
        "balanced": route_to_geojson(G, balanced)
    }
```

### Algorithm Comparison

| Algorithm | Use Case | Complexity |
|---|---|---|
| **Dijkstra** | Single-source shortest path, works for moderate graphs | O((V+E) log V) |
| **A\*** | Faster in practice with geographic heuristic (straight-line distance) | O(E) best case |
| **Bidirectional A\*** | Large city networks, 2–5× faster than A\* | O(E/2) |

**Recommendation:** Use A\* with Euclidean distance heuristic (osmnx provides this). For real-time updates (new damage reported), use incremental D\* Lite algorithm which avoids recomputing the entire path.

### Road Quality Penalty System

```python
def damage_penalty(severity_score, road_class):
    """Returns travel time multiplier based on road damage."""
    base_penalty = severity_score / 100  # 0 to 1
    
    # Emergency vehicles care more about extreme damage
    if severity_score > 80:
        return 3.0   # Road effectively impassable for ambulance
    elif severity_score > 60:
        return 2.0   # Significant slowdown + risk
    elif severity_score > 40:
        return 1.4   # Moderate slowdown
    elif severity_score > 20:
        return 1.1   # Minor slowdown
    else:
        return 1.0   # Normal travel time
```

### Real-Time Updates

- New defect detected → Redis pub/sub broadcasts to route engine
- Route engine updates affected edge weights
- WebSocket pushes updated route to emergency vehicle app within 2 seconds
- Prediction layer feeds expected deterioration into overnight edge weight updates

---

## 8. CITIZEN REPORTING SYSTEM

### Workflow

```
Citizen opens app
    ↓
Takes photo or video of road damage
    ↓
App captures GPS coordinates (automatic)
    ↓
Upload to /api/v1/reports (multipart form)
    ↓
Backend queues image for AI classification
    ↓
YOLOv11 classifies damage type + severity
    ↓
Defect record created in PostGIS database
    ↓
Citizen receives notification: "Your report has been classified as 
[Pothole, Severity: High] and assigned to maintenance team"
    ↓
Map marker appears on public damage map
    ↓
When resolved, citizen receives closure notification
```

### Backend Design

```python
# FastAPI endpoint
@router.post("/reports")
async def submit_citizen_report(
    image: UploadFile = File(...),
    lat: float = Form(...),
    lng: float = Form(...),
    description: str = Form(None),
    user_id: str = Form(...)
):
    # 1. Store image in S3
    image_url = await storage.upload(image, prefix="citizen-reports")
    
    # 2. Queue for AI classification (async, don't block response)
    task_id = await celery_app.send_task(
        "classify_report",
        args=[image_url, lat, lng, user_id]
    )
    
    # 3. Return immediate acknowledgment
    return {
        "status": "received",
        "task_id": task_id,
        "message": "Your report is being analyzed. You'll be notified shortly."
    }

# Celery background task
@celery.task
def classify_report(image_url, lat, lng, user_id):
    image = download_image(image_url)
    results = yolo_model.predict(image)
    
    if results.boxes:
        best = max(results.boxes, key=lambda b: b.conf)
        defect_class = CLASS_NAMES[int(best.cls)]
        severity = compute_severity(best, lat, lng, source='citizen')
        
        defect = Defect(
            location=f"POINT({lng} {lat})",
            defect_class=defect_class,
            severity_score=severity,
            image_url=image_url,
            reported_by='citizen',
            citizen_user_id=user_id
        )
        db.add(defect)
        db.commit()
        
        notify_user(user_id, defect_class, severity)
    else:
        notify_user(user_id, error="No road damage detected in image")
```

### Duplicate Detection

```python
# Before creating new report, check if nearby defect already exists
def find_duplicate(lat, lng, defect_class, radius_meters=15):
    return db.execute("""
        SELECT id FROM defects
        WHERE ST_DWithin(
            location,
            ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)::geography,
            :radius
        )
        AND defect_class = :class
        AND status != 'resolved'
        ORDER BY detected_at DESC LIMIT 1
    """, {"lat": lat, "lng": lng, "radius": radius_meters, "class": defect_class})
```

---

## 9. GOVERNMENT DECISION SUPPORT DASHBOARD

### Page 1: Overview

**KPIs (top cards):**
- Total Active Defects | Change from last week
- Critical Defects (score > 75) | Urgent count
- Roads Inspected Today | km covered
- Average City Road Health Score | Trend arrow

**Charts:**
- Defects by class (donut chart)
- Severity distribution (histogram)
- Weekly defect trend (line chart, 90 days)
- Top 5 worst road segments (ranked bar)

**Actions:** Export PDF report | Download GeoJSON | Trigger bulk reassignment

---

### Page 2: Live Detection Map

**Map layers (toggleable):**
- Defect markers (clustered, color by severity)
- Heatmap overlay (intensity = avg severity)
- Road segment health (green/yellow/orange/red coloring)
- Active maintenance vehicles (real-time GPS tracking)
- Emergency vehicle positions (real-time)

**Filters:** Date range | Severity band | Defect class | Road classification | Status

**Actions:** Click defect → side panel with image, severity, history, assign button

---

### Page 3: Road Health Analytics

**KPIs:**
- City-wide health score (0–100)
- % roads in critical condition
- % roads maintained on schedule

**Charts:**
- Road health score by zone/ward (choropleth map)
- Defect density per km² (H3 hexagon map)
- Seasonal trend (monsoon impact visible)
- Road class breakdown (highway vs local)

**Table:** Top 20 road segments by defect count | health score | last inspection

---

### Page 4: Deterioration Forecast

**KPIs:**
- Segments projected to reach critical in next 30 days
- Estimated repair cost if deferred vs immediate
- Monsoon risk index

**Charts:**
- 30-day forecast curve per selected road segment
- Risk category distribution: next 7 / 14 / 30 days (stacked bar)
- Rainfall vs deterioration correlation scatter plot

**Table:** Priority list — segment | current score | predicted score | risk | action

---

### Page 5: Maintenance Prioritization

**Smart Priority Queue — auto-ranked by:**

```
Priority = 0.4 × Severity + 0.3 × Traffic_volume 
         + 0.2 × Predicted_deterioration + 0.1 × Complaint_count
```

**Table columns:** Rank | Segment | Location | Score | Predicted (30d) | Traffic | Complaints | Assigned To | Status | Actions

**Filters:** Zone | Budget range | Repair type | Team availability

**Actions:** Assign work order | Export for contractor | Bulk assign | Download maintenance schedule

---

### Page 6: Emergency Routing

**Live emergency map showing:**
- Current road closures
- High-severity zones (overlaid on route map)
- Active emergency vehicles with route lines

**Route planner UI:**
- Origin input | Destination input
- Route type toggle: Fastest / Safest / Balanced
- One-click route to any hospital, fire station, police station

**Table:** Recent emergency route requests | origin | destination | route type | damage avoided | time

---

### Page 7: Citizen Reports

**KPIs:**
- Total reports this month | % verified by AI | % resolved
- Average resolution time | SLA compliance %

**Table:** Report ID | Location | Class | Severity | Submitted | Status | Assigned Team | Actions

**Charts:**
- Reports per day trend
- Resolution time distribution
- Report source breakdown (app vs web vs IVR)

**Actions:** Verify report | Assign | Reject | Merge with existing defect

---

## 10. DATABASE DESIGN

### ER Diagram

```
USERS ─────────────────────────────────────────────────
  user_id (PK)                                        │
  role: [citizen, admin, maintenance, emergency]       │
  name, email, phone                                  │
  created_at                                          │
                                                       │ reports
ROAD_SEGMENTS ──────────────────────────────────────   │
  segment_id (PK)                                    │ │
  osm_id                                             │ │
  name                                               │ │
  road_class                                         │ │
  geometry (LINESTRING, PostGIS)                     │ │
  health_score                                       │ │
  last_inspected                                     │ │
  last_maintained                                    │ │
       │ 1:N                                         │ │
       ▼                                             │ │
DEFECTS ←────────────────────────────────────────────┘ │
  defect_id (PK)                              assigned_by│
  segment_id (FK → road_segments)                    │ │
  defect_class                                       │ │
  severity_score                                     │ │
  confidence                                         │ │
  bbox_area_ratio                                    │ │
  image_url                                          │ │
  location (POINT, PostGIS)                          │ │
  detected_at                                        │ │
  reported_by                                        │ │
  status                                             │ │
  resolved_at                                        │ │
  citizen_user_id (FK → users)  ─────────────────────┘ │
       │ 1:N                                            │
       ▼                                                │
SEVERITY_HISTORY                                        │
  history_id (PK)                                       │
  defect_id (FK)                                        │
  score                                                 │
  recorded_at                                           │
  trigger: [auto_rescan, maintenance, citizen]           │
                                                         │
MAINTENANCE_ORDERS ──────────────────────────────────────┘
  order_id (PK)
  defect_id (FK → defects)
  assigned_to (FK → users)
  created_by (FK → users)
  status: [draft, assigned, in_progress, completed]
  priority
  scheduled_date
  completed_date
  cost_estimate
  cost_actual
  notes

DETERIORATION_PREDICTIONS
  prediction_id (PK)
  segment_id (FK → road_segments)
  predicted_at
  forecast_date           (30 days ahead)
  predicted_score
  risk_category
  model_version
  feature_snapshot (JSON)

ROUTE_REQUESTS
  request_id (PK)
  requested_by (FK → users)
  origin_lat, origin_lng
  destination_lat, destination_lng
  route_type: [fastest, safest, balanced]
  route_geojson (TEXT)
  avg_damage_avoided
  created_at
```

### Key Indexes

```sql
CREATE INDEX idx_defects_gist ON defects USING GIST(location);
CREATE INDEX idx_defects_status ON defects(status);
CREATE INDEX idx_defects_severity ON defects(severity_score DESC);
CREATE INDEX idx_segments_gist ON road_segments USING GIST(geometry);
CREATE INDEX idx_predictions_segment_date ON deterioration_predictions(segment_id, forecast_date);
```

---

## 11. COMPLETE TECH STACK

### Frontend

| Technology | Why |
|---|---|
| **Next.js 14** | SSR for dashboard performance; App Router for clean page structure |
| **React 18** | Component reuse across map, tables, charts |
| **Tailwind CSS** | Rapid styling without custom CSS; dark mode out of box |
| **Leaflet.js** | Free, lightweight map library; excellent React integration via react-leaflet |
| **Recharts** | Declarative chart components for React |
| **shadcn/ui** | Pre-built professional UI components |

### Backend

| Technology | Why |
|---|---|
| **FastAPI** | Fastest Python web framework; auto OpenAPI docs; async support |
| **Celery + Redis** | Background task queue for AI inference (non-blocking) |
| **SQLAlchemy** | ORM with PostGIS integration via GeoAlchemy2 |
| **Alembic** | Database migrations |
| **Pydantic** | Request/response validation |

### AI/ML

| Technology | Why |
|---|---|
| **PyTorch 2.x** | Dominant deep learning framework; required for YOLOv11 |
| **Ultralytics** | YOLOv11 wrapper; handles training, export, inference |
| **OpenCV** | Frame extraction, preprocessing, visualization |
| **XGBoost** | Tabular ML for deterioration prediction |
| **scikit-learn** | Feature engineering, evaluation |
| **ONNX Runtime** | Optimized inference in production |

### Database

| Technology | Why |
|---|---|
| **PostgreSQL 15** | Robust, ACID compliant, industry standard |
| **PostGIS 3.3** | Spatial query extension; essential for GPS-based queries |
| **Redis 7** | Caching dashboard KPIs; WebSocket pub/sub; Celery broker |
| **AWS S3 / GCS** | Cheap, scalable image/video storage |

### Cloud & DevOps

| Technology | Why |
|---|---|
| **Docker + Docker Compose** | Single-command local dev + production parity |
| **AWS EC2 / GCP Compute** | GPU instance for model inference |
| **AWS RDS / Cloud SQL** | Managed PostgreSQL with PostGIS |
| **GitHub Actions** | CI/CD for auto-deploy |
| **NGINX** | Reverse proxy + SSL termination |

---

## 12. DEVELOPMENT ROADMAP

### Phase 1: MVP (Hackathon — 48 to 72 hours)

**Goal:** Demonstrate the core concept end-to-end with real data.

**Features:**
- YOLOv11 inference on uploaded images (fine-tuned on RDD2022)
- Basic severity scoring (size + class only)
- FastAPI backend with detect, report, and map endpoints
- PostgreSQL + PostGIS with defect storage
- Next.js dashboard: map view + defect table
- Citizen report upload via simple web form
- Basic route optimization (A\* on static graph, damage penalty)

**Deliverables:**
- Working demo with 3–5 real road images from local area
- Live map showing tagged defects with severity
- Route comparison: fastest vs. damage-aware
- Slide deck with architecture diagram

**Team Split (4 people):**
- Person 1: AI model fine-tuning + severity scorer
- Person 2: FastAPI backend + PostgreSQL schema
- Person 3: Next.js dashboard + Leaflet map
- Person 4: Citizen app + integration + slides

**Timeline:** Day 1 — model + API; Day 2 — frontend + demo prep; Day 3 — polish + practice

---

### Phase 2: Advanced AI Version (1–3 months post-hackathon)

**Features:**
- Real-time video stream processing via Kafka
- Full severity scoring (traffic + weather + history)
- Deterioration prediction model (XGBoost, trained on synthetic data)
- Emergency routing API integrated with actual ambulance dispatch
- Mobile app (React Native) for maintenance teams
- Citizen report system with duplicate detection and notifications
- Dashboard pages: Forecast + Maintenance Queue
- Drone video integration via RTSP stream

**Deliverables:**
- Production API with auth (JWT)
- Mobile apps for Android
- Deterioration prediction with 30-day output
- Docker Compose full stack deployment
- 100+ real defects from local road scanning

---

### Phase 3: Startup-Grade Production (3–12 months)

**Features:**
- Multi-city deployment with city-level tenant isolation
- Edge AI deployment (NVIDIA Jetson Orin on vehicles)
- TFT model for multi-horizon forecasting
- Integration with government ERP for work order push
- Budget forecasting module (cost of repair now vs later)
- Public API for third-party integration (Uber, delivery platforms)
- Incident management with SLA tracking and reporting
- Offline-capable mobile app for low-connectivity rural zones
- WhatsApp bot for citizen reporting (via Twilio)
- ISRO Bhuvan / NDMA integration for disaster context

**Deliverables:**
- SaaS platform with per-city pricing
- Certifications: ISO 27001, CERT-In compliance
- Pilot contract with 1–2 municipal corporations
- Series A pitch deck backed by real metrics

---

## 13. HACKATHON STRATEGY

### What Makes This Win

Most hackathon submissions are "pothole detectors with a map." Here is why RoadSense AI is different:

**1. Predictive Intelligence (not just reactive)**
You predict failure before it happens. No other team will show a 30-day forecast with a confidence band. This alone separates you from 90% of submissions.

**2. Emergency Services Integration**
The ambulance routing use case is emotionally compelling. "This system could save a life" is a sentence that wins hackathons. Demo it with a real before/after route comparison.

**3. Government Decision Support, Not Just Detection**
Show the maintenance prioritization queue. Show a government officer looking at a ranked list and clicking "Assign." That's a product, not a prototype.

**4. End-to-End Data Flow**
Show the full pipeline live: take a photo of a road → upload → AI detects → map marker appears → severity computed → maintenance queue updates. Judges want to see it move.

**5. Economic Framing**
Quantify impact: "Deferring a ₹50,000 repair today costs ₹5 lakh in 6 months when the road fails completely." Add a cost-of-inaction calculator to the dashboard.

**6. Smart City Integration**
Explicitly name integration with Smart City Mission, PM GatiShakti, and PMGSY portals. Judges from government or funded by government programs respond to this.

**7. Scalability Story**
One slide showing: 1 city → 10 cities → national highway network. Each stage is incremental engineering work, not a restart.

### Unique Innovations to Highlight

- H3 hexagonal heatmap aggregation (not used in typical demos)
- Deterioration prediction with explainable AI (SHAP values showing why a road is predicted to fail)
- Damage-aware emergency routing with three variants (fastest / safest / balanced)
- Citizen credibility scoring (frequent accurate reporters get higher trust weight)
- Economic impact calculator (maintenance deferral cost projection)

---

## 14. FINAL OUTPUT REFERENCE

### Folder Structure

```
roadsense-ai/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app entry point
│   │   ├── api/
│   │   │   ├── detection.py     # /detect endpoint
│   │   │   ├── reports.py       # /reports endpoint
│   │   │   ├── routing.py       # /route endpoint
│   │   │   ├── dashboard.py     # /dashboard/* endpoints
│   │   │   └── predictions.py   # /predict endpoint
│   │   ├── models/
│   │   │   ├── defect.py        # SQLAlchemy ORM models
│   │   │   ├── segment.py
│   │   │   └── prediction.py
│   │   ├── services/
│   │   │   ├── yolo_service.py  # YOLOv11 inference wrapper
│   │   │   ├── severity.py      # Scoring engine
│   │   │   ├── routing.py       # A* graph engine
│   │   │   └── forecast.py      # XGBoost prediction
│   │   ├── tasks/
│   │   │   └── celery_tasks.py  # Async classification tasks
│   │   └── database.py          # DB connection + PostGIS config
│   ├── ml/
│   │   ├── train_yolo.py        # YOLOv11 fine-tuning
│   │   ├── train_forecast.py    # XGBoost training
│   │   └── models/
│   │       ├── yolo11_road.pt   # Trained YOLO weights
│   │       └── xgb_forecast.pkl # Trained forecast model
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── dashboard/
│   │   │   │   ├── page.tsx        # Overview
│   │   │   │   ├── map/page.tsx    # Live detection map
│   │   │   │   ├── forecast/page.tsx
│   │   │   │   ├── maintenance/page.tsx
│   │   │   │   └── emergency/page.tsx
│   │   │   └── report/page.tsx     # Citizen reporting
│   │   ├── components/
│   │   │   ├── DamageMap.tsx
│   │   │   ├── SeverityCard.tsx
│   │   │   ├── ForecastChart.tsx
│   │   │   └── RouteComparison.tsx
│   │   └── lib/
│   │       └── api.ts              # API client
│   └── Dockerfile
├── mobile/
│   └── (React Native app — Phase 2)
├── docker-compose.yml
├── nginx.conf
└── .env.example
```

### API Structure

```
POST   /api/v1/detect              # Detect damage in uploaded image
POST   /api/v1/reports             # Citizen report submission
GET    /api/v1/defects             # List defects with filters
GET    /api/v1/defects/{id}        # Single defect detail
GET    /api/v1/segments            # Road segments with health scores
GET    /api/v1/heatmap             # H3 heatmap data for map layer
GET    /api/v1/dashboard/overview  # KPI summary
GET    /api/v1/dashboard/forecast  # 30-day predictions
POST   /api/v1/route               # Emergency route computation
POST   /api/v1/maintenance         # Create work order
GET    /api/v1/maintenance         # List work orders
PATCH  /api/v1/maintenance/{id}    # Update work order status
WS     /ws/live                    # WebSocket for real-time defect feed
```

### Deployment Architecture

```
Internet
    ↓
[Cloudflare CDN / AWS CloudFront]
    ↓
[NGINX Load Balancer — SSL termination]
    ├── /api/* → FastAPI (2× EC2 t3.medium)
    └── /* → Next.js (Vercel or EC2)
                  ↓
         [Redis ElastiCache]
         [Celery Workers — 2× EC2 t3.large with GPU]
                  ↓
         [PostgreSQL + PostGIS — RDS db.t3.large]
                  ↓
         [S3 — image/video storage]
                  ↓
         [YOLOv11 inference — EC2 g4dn.xlarge]
```

### Step-by-Step Implementation Order

**Week 1 (Hackathon):**
1. Set up Docker Compose with PostgreSQL + PostGIS + Redis + FastAPI + Next.js
2. Download RDD2022 dataset; annotate 200 local images via Roboflow
3. Fine-tune YOLOv11m for 50 epochs; validate mAP
4. Implement `/detect` endpoint with ONNX inference
5. Implement severity scorer (size + class weights)
6. PostGIS schema creation + defect insert endpoint
7. Leaflet map in Next.js showing defect markers from API
8. Basic A\* route computation with damage penalty
9. Citizen report upload form
10. Demo preparation: 5 local road photos, live walkthrough script

**Week 2–4 (Post-hackathon):**
11. Kafka integration for video stream ingestion
12. Full severity scorer with traffic + weather APIs
13. Celery async task queue for classification
14. XGBoost forecast model training pipeline
15. Forecast API endpoint + dashboard page
16. Maintenance queue with assignment workflow
17. JWT authentication for multi-role access
18. React Native citizen app (Android)

**Month 2–3:**
19. TFT model for multi-horizon forecasting
20. Edge deployment pipeline (ONNX on Jetson)
21. Multi-city architecture (row-level tenant isolation)
22. Government API integrations
23. Load testing + performance tuning
24. Pilot deployment negotiation with city corporation

---

*RoadSense AI — Built for Smart Cities. Designed for Scale.*
