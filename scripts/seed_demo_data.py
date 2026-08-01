"""
seed_demo_data.py — Populate database with realistic demo defects
=================================================================
Run this ONCE before your hackathon demo to fill the map with
realistic-looking road defects across your city.

This creates 40 defects spread across Madurai / Tiruchirappalli
with varied classes, severities, and statuses.

Run with:
  cd C:\Projects\roadsense-ai\backend
  venv\Scripts\activate
  python ../scripts/seed_demo_data.py
"""

import sys, os, random, requests
from datetime import datetime, timedelta

# ── Config ────────────────────────────────────────────────────────────────
API_BASE = "http://localhost:8000"

# Center coordinates for Tiruchirappalli, Tamil Nadu
# Defects will be scattered within ~3km radius
CENTER_LAT = 10.7905
CENTER_LNG = 78.7047

# 7 classes matching YOUR data.yaml
CLASSES = [
    "pothole",
    "alligator_cracking",
    "longitudinal_cracking",
    "transverse_cracking",
    "edge_cracking",
    "rutting",
    "patching",
]

# Road names for realistic display
ROAD_NAMES = [
    "Anna Salai", "Bharathidasan Road", "Thillai Nagar Main Road",
    "Cantonment Road", "Rockfort Road", "Karur Bypass",
    "Lawson's Road", "Williams Road", "Salai Road",
    "Puthur Main Road", "Ariyamangalam Road", "Vayalur Road",
]

ROAD_CLASSES = ["national_highway", "urban_arterial", "state_highway", "local"]

def random_nearby(center_lat, center_lng, radius_deg=0.025):
    """Generate a random lat/lng within radius_deg of center."""
    lat = center_lat + random.uniform(-radius_deg, radius_deg)
    lng = center_lng + random.uniform(-radius_deg, radius_deg)
    return round(lat, 6), round(lng, 6)

def check_backend():
    """Make sure the backend is running."""
    try:
        r = requests.get(f"{API_BASE}/health", timeout=5)
        if r.status_code == 200:
            print("✅ Backend is running")
            return True
    except Exception:
        pass
    print("❌ Backend is not running!")
    print("   Start it first:")
    print("   cd backend && venv\\Scripts\\activate && uvicorn app.main:app --reload --port 8000")
    return False

def seed_via_sql():
    """
    Direct database insert (faster than API, used when images aren't needed).
    Uses psycopg2 directly.
    """
    try:
        import psycopg2
    except ImportError:
        print("Installing psycopg2...")
        os.system(f"{sys.executable} -m pip install psycopg2-binary -q")
        import psycopg2

    DB_URL = os.getenv("DATABASE_URL", "postgresql://roadsense:roadsense123@localhost:5432/roadsense")

    print(f"\n🔗 Connecting to database...")
    conn = psycopg2.connect(DB_URL)
    cur  = conn.cursor()

    # Check PostGIS is available
    cur.execute("SELECT PostGIS_Version();")
    print(f"✅ PostGIS: {cur.fetchone()[0][:20]}")

    # Clear existing demo data (keep real detections)
    cur.execute("DELETE FROM defects WHERE notes LIKE '%[DEMO]%'")
    deleted = cur.rowcount
    if deleted > 0:
        print(f"🗑  Removed {deleted} old demo records")

    # ── Seed road segments first ──────────────────────────────────────
    print("\n📍 Seeding road segments...")
    segments_inserted = 0
    for road_name in ROAD_NAMES:
        lat1, lng1 = random_nearby(CENTER_LAT, CENTER_LNG)
        lat2, lng2 = random_nearby(CENTER_LAT, CENTER_LNG, 0.01)
        health = random.randint(30, 90)
        road_class = random.choice(ROAD_CLASSES)

        cur.execute("""
            INSERT INTO road_segments (name, road_class, health_score, geometry, last_inspected)
            VALUES (%s, %s, %s,
                ST_GeomFromText(%s, 4326),
                NOW() - INTERVAL '%s days')
            ON CONFLICT DO NOTHING
        """, (
            road_name, road_class, health,
            f"LINESTRING({lng1} {lat1}, {lng2} {lat2})",
            random.randint(1, 90)
        ))
        segments_inserted += 1

    conn.commit()
    print(f"✅ {segments_inserted} road segments seeded")

    # ── Get segment IDs ───────────────────────────────────────────────
    cur.execute("SELECT id FROM road_segments LIMIT 20")
    segment_ids = [row[0] for row in cur.fetchall()]

    # ── Seed defects ──────────────────────────────────────────────────
    print("\n🔴 Seeding defects...")

    SEVERITY_BY_CLASS = {
        "pothole":               (60, 95),
        "alligator_cracking":    (50, 85),
        "rutting":               (45, 80),
        "edge_cracking":         (40, 75),
        "longitudinal_cracking": (35, 70),
        "transverse_cracking":   (30, 65),
        "patching":              (10, 35),
    }

    REPORTERS = ["system", "system", "system", "citizen", "citizen", "drone"]
    STATUSES  = ["open", "open", "open", "open", "assigned", "resolved"]

    defects_inserted = 0
    for i in range(42):  # 42 defects
        cls     = CLASSES[i % len(CLASSES)]
        lat, lng = random_nearby(CENTER_LAT, CENTER_LNG)
        sev_min, sev_max = SEVERITY_BY_CLASS[cls]
        severity    = round(random.uniform(sev_min, sev_max), 2)
        confidence  = round(random.uniform(0.55, 0.97), 3)
        reported_by = random.choice(REPORTERS)
        status      = random.choice(STATUSES)
        seg_id      = random.choice(segment_ids) if segment_ids else None
        days_ago    = random.randint(0, 45)
        detected_at = datetime.now() - timedelta(days=days_ago, hours=random.randint(0, 23))

        bbox_ratio  = round(random.uniform(0.005, 0.08), 4)

        cur.execute("""
            INSERT INTO defects
              (segment_id, defect_class, severity_score, confidence,
               bbox_area_ratio, location, detected_at, reported_by, status, notes)
            VALUES
              (%s, %s, %s, %s, %s,
               ST_SetSRID(ST_MakePoint(%s, %s), 4326),
               %s, %s, %s, %s)
        """, (
            seg_id, cls, severity, confidence,
            bbox_ratio, lng, lat,
            detected_at, reported_by, status,
            f"[DEMO] Auto-seeded defect #{i+1}"
        ))
        defects_inserted += 1

    conn.commit()
    cur.close()
    conn.close()

    print(f"✅ {defects_inserted} defects seeded across {len(segment_ids)} road segments")
    print(f"\n📊 Data breakdown:")
    print(f"   Classes:    {len(CLASSES)} types")
    print(f"   Severities: varied (10–95)")
    print(f"   Reporters:  system / citizen / drone")
    print(f"   Statuses:   open / assigned / resolved")
    print(f"   Date range: last 45 days")


if __name__ == "__main__":
    print("=" * 55)
    print("RoadSense AI — Demo Data Seeder")
    print("=" * 55)

    if not check_backend():
        sys.exit(1)

    seed_via_sql()

    print("\n" + "=" * 55)
    print("✅ Seeding complete!")
    print("   Open http://localhost:3000/dashboard")
    print("   You should now see defects on the map and in charts.")
    print("=" * 55)
