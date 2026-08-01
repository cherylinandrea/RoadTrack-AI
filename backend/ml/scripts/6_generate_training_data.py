"""
SCRIPT 6 of 7 — Generate Synthetic Training Data for Deterioration Prediction
===============================================================================
We don't have years of historical road data, so we SIMULATE it using
real-world road deterioration physics (AASHTO pavement degradation model).

This script creates a CSV file with:
  - 500 simulated road segments
  - Each with 90 days of history
  - Features: crack_density, pothole_count, rainfall, traffic, road_age, etc.
  - Target: deterioration_score 30 days in the future

The physics model is calibrated to Indian road conditions:
  - Monsoon rainfall dramatically accelerates deterioration
  - High traffic load on local roads causes faster fatigue
  - Roads older than 10 years deteriorate faster

Run with:
  cd C:\Projects\roadsense-ai\backend
  venv\Scripts\activate
  python ml/scripts/6_generate_training_data.py
"""

import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random

# ── Output path ───────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "ml", "datasets")
os.makedirs(OUTPUT_DIR, exist_ok=True)
OUTPUT_CSV = os.path.join(OUTPUT_DIR, "deterioration_training_data.csv")

print("=" * 60)
print("RoadSense AI — Synthetic Deterioration Training Data Generator")
print("=" * 60)

# ── Constants from Indian road research ───────────────────────────────────
ROAD_TYPES = {
    "national_highway": {"traffic_mult": 1.8, "quality_base": 85},
    "state_highway":    {"traffic_mult": 1.4, "quality_base": 75},
    "urban_arterial":   {"traffic_mult": 1.2, "quality_base": 65},
    "local":            {"traffic_mult": 0.8, "quality_base": 55},
}

# Monthly average rainfall for Tamil Nadu (mm) — peaks in Oct/Nov monsoon
MONTHLY_RAINFALL_TN = {
    1: 15,  2: 8,   3: 12,  4: 25,
    5: 45,  6: 55,  7: 70,  8: 80,
    9: 110, 10: 200, 11: 280, 12: 120,
}

def simulate_rainfall(date: datetime, noise: float = 0.3) -> float:
    """Simulate daily rainfall based on Tamil Nadu seasonal patterns."""
    base = MONTHLY_RAINFALL_TN[date.month] / 30
    noise_factor = random.gauss(1.0, noise)
    if random.random() < 0.05:
        noise_factor *= 4
    return max(0, base * noise_factor)

def compute_deterioration_rate(
    road_age_years: float,
    road_type: str,
    rainfall_30d: float,
    traffic_volume: float,
    current_score: float,
    days_since_maintenance: float,
) -> float:
    """
    Compute daily deterioration rate using AASHTO-inspired model.
    Based on: IRC:37-2018 (Indian Roads Congress pavement design guidelines)
    """
    params = ROAD_TYPES[road_type]
    age_factor          = 1 + (road_age_years / 20) ** 1.5
    rain_factor         = 1 + (rainfall_30d / 200) ** 1.8
    traffic_factor      = params["traffic_mult"] * (traffic_volume / 10000) ** 0.4
    maint_factor        = 1 + np.exp(days_since_maintenance / 180) * 0.3
    damage_acceleration = 1 + max(0, (60 - current_score) / 60) * 0.5
    daily_rate = (
        0.05
        * age_factor
        * rain_factor
        * traffic_factor
        * maint_factor
        * damage_acceleration
    )
    return daily_rate


def generate_segment_history(segment_id: int) -> list:
    """Generate 120 days of history for one road segment."""
    road_type   = random.choice(list(ROAD_TYPES.keys()))
    road_age    = random.uniform(1, 25)
    traffic_vol = random.uniform(500, 30000)
    last_maint  = random.randint(0, 365)

    base_score    = ROAD_TYPES[road_type]["quality_base"]
    age_penalty   = min(40, road_age * 1.5)
    maint_bonus   = max(0, 20 - last_maint / 20)
    initial_score = max(10, base_score - age_penalty + maint_bonus + random.gauss(0, 5))

    records       = []
    current_score = initial_score
    start_date    = datetime(2024, 1, 1) + timedelta(days=random.randint(0, 90))

    for day in range(120):
        date     = start_date + timedelta(days=day)
        rainfall = simulate_rainfall(date)
        rain_7d  = sum(simulate_rainfall(date - timedelta(days=i)) for i in range(7))
        rain_30d = sum(simulate_rainfall(date - timedelta(days=i)) for i in range(30))

        rate = compute_deterioration_rate(
            road_age_years=road_age,
            road_type=road_type,
            rainfall_30d=rain_30d,
            traffic_volume=traffic_vol,
            current_score=current_score,
            days_since_maintenance=last_maint + day,
        )
        rate          *= random.gauss(1.0, 0.2)
        current_score  = max(0, current_score - rate)

        if current_score < 40 and random.random() < 0.003:
            repair_amount = random.uniform(20, 40)
            current_score = min(100, current_score + repair_amount)
            last_maint    = 0

        crack_density = max(0, (100 - current_score) * 0.15 + random.gauss(0, 1))
        pothole_count = max(0, int((100 - current_score) * 0.08 + random.gauss(0, 0.5)))

        records.append({
            "segment_id":             segment_id,
            "date":                   date.strftime("%Y-%m-%d"),
            "road_type":              road_type,
            "road_age_years":         round(road_age, 1),
            "traffic_volume":         round(traffic_vol, 0),
            "days_since_maintenance": last_maint + day,
            "rainfall_today_mm":      round(rainfall, 2),
            "rainfall_7d_mm":         round(rain_7d, 2),
            "rainfall_30d_mm":        round(rain_30d, 2),
            "current_score":          round(current_score, 2),
            "crack_density":          round(crack_density, 3),
            "pothole_count":          pothole_count,
            "score_7d_ago":           None,
            "score_30d_ago":          None,
            "target_score_30d":       None,
            "target_risk_category":   None,
        })

    for i, record in enumerate(records):
        record["score_7d_ago"]  = records[i - 7]["current_score"]  if i >= 7  else records[0]["current_score"]
        record["score_30d_ago"] = records[i - 30]["current_score"] if i >= 30 else records[0]["current_score"]
        if i + 30 < len(records):
            future_score = records[i + 30]["current_score"]
            record["target_score_30d"] = round(future_score, 2)
            if future_score < 30:   record["target_risk_category"] = "Critical"
            elif future_score < 50: record["target_risk_category"] = "High"
            elif future_score < 70: record["target_risk_category"] = "Medium"
            else:                   record["target_risk_category"] = "Low"

    return [r for r in records if r["target_score_30d"] is not None]


# ── Generate data for 500 segments ───────────────────────────────────────
NUM_SEGMENTS = 500
print(f"\nGenerating {NUM_SEGMENTS} road segments × 90 days = ~{NUM_SEGMENTS * 90:,} training records...")

all_records = []
for seg_id in range(NUM_SEGMENTS):
    records = generate_segment_history(seg_id)
    all_records.extend(records)
    if (seg_id + 1) % 100 == 0:
        print(f"  Progress: {seg_id + 1}/{NUM_SEGMENTS} segments done")

# ── Save to CSV ───────────────────────────────────────────────────────────
df = pd.DataFrame(all_records)
df = df.dropna()

print(f"\n✅ Generated {len(df):,} training records")
print(f"\n📊 Dataset statistics:")
print(f"   Rows:         {len(df):,}")
print(f"   Columns:      {len(df.columns)}")
print(f"   Score range:  {df['current_score'].min():.1f} – {df['current_score'].max():.1f}")
print(f"   Target range: {df['target_score_30d'].min():.1f} – {df['target_score_30d'].max():.1f}")
print(f"\n   Risk category distribution:")
print(df['target_risk_category'].value_counts().to_string(header=False))

df.to_csv(OUTPUT_CSV, index=False)
print(f"\n✅ Saved to: {OUTPUT_CSV}")
print("\nNow run: python ml/scripts/7_train_forecast.py")
