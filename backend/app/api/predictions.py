"""
api/predictions.py — Road Deterioration Prediction Endpoints

GET  /api/v1/forecast/segments        → 30-day predictions for all road segments
GET  /api/v1/forecast/segment/{id}    → single segment detailed prediction
POST /api/v1/forecast/predict         → predict with custom inputs (demo/testing)
GET  /api/v1/forecast/model-info      → model accuracy + training metadata
GET  /api/v1/forecast/risk-summary    → count by risk category (for dashboard)
"""
import random
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import get_db
from app.services.forecast import predict_segment, get_model_info, score_to_category, score_to_color

router = APIRouter(prefix="/api/v1/forecast", tags=["Deterioration Forecast"])


# ── Pydantic model for manual prediction input ────────────────────────────
class PredictRequest(BaseModel):
    current_score:          float = 65.0
    score_7d_ago:           float = 67.0
    score_30d_ago:          float = 70.0
    crack_density:          float = 4.5
    pothole_count:          int   = 2
    rainfall_7d_mm:         float = 45.0
    rainfall_30d_mm:        float = 120.0
    road_age_years:         float = 8.0
    traffic_volume:         float = 5000.0
    days_since_maintenance: float = 90.0
    road_type:              str   = "urban_arterial"


# ── Helper: build features from a road segment in the DB ─────────────────
def _build_segment_features(segment, db: Session) -> dict:
    """
    Compute prediction input features for a road segment using
    its defects in the database.
    """
    seg_id = segment.id

    # Count defects on this segment
    stats = db.execute(text("""
        SELECT
            COUNT(*)                    AS total_defects,
            COUNT(*) FILTER (WHERE defect_class = 'pothole')            AS pothole_count,
            COUNT(*) FILTER (WHERE defect_class LIKE '%crack%')         AS crack_count,
            COALESCE(AVG(severity_score), 0)                            AS avg_severity
        FROM defects
        WHERE segment_id = :sid AND status != 'resolved'
    """), {"sid": seg_id}).first()

    pothole_count = int(stats.pothole_count or 0)
    crack_count   = int(stats.crack_count or 0)
    avg_severity  = float(stats.avg_severity or 0)

    # Estimate current score from health_score in segment table
    current_score = float(segment.health_score or 100)

    # Simulate historical scores (slight decay back in time)
    score_7d_ago  = min(100, current_score + random.uniform(0.5, 2.0))
    score_30d_ago = min(100, current_score + random.uniform(2.0, 8.0))

    # Crack density estimate from detected cracks
    seg_length_km = 0.5   # assume 0.5km avg segment length
    crack_density = crack_count / seg_length_km

    # Rainfall — use Tamil Nadu seasonal averages (live API in Phase 2)
    from datetime import datetime
    month = datetime.now().month
    MONTHLY_RAIN = {1:15,2:8,3:12,4:25,5:45,6:55,7:70,8:80,9:110,10:200,11:280,12:120}
    daily_rain   = MONTHLY_RAIN.get(month, 30) / 30
    rainfall_7d  = daily_rain * 7  * random.uniform(0.7, 1.3)
    rainfall_30d = daily_rain * 30 * random.uniform(0.7, 1.3)

    # Maintenance history
    days_since = 90
    if segment.last_maintained:
        from datetime import date
        days_since = (date.today() - segment.last_maintained.date()).days

    return {
        "current_score":          current_score,
        "score_7d_ago":           score_7d_ago,
        "score_30d_ago":          score_30d_ago,
        "crack_density":          crack_density,
        "pothole_count":          pothole_count,
        "rainfall_7d_mm":         rainfall_7d,
        "rainfall_30d_mm":        rainfall_30d,
        "road_age_years":         10.0,   # default; add to DB schema in Phase 2
        "traffic_volume":         5000.0,
        "days_since_maintenance": days_since,
        "road_type":              segment.road_class or "urban_arterial",
    }


# ── Endpoints ─────────────────────────────────────────────────────────────

@router.get("/model-info")
def model_info():
    """Return model training metadata and accuracy metrics."""
    return get_model_info()


@router.get("/risk-summary")
def risk_summary(db: Session = Depends(get_db)):
    """
    Quick count of road segments by predicted risk category.
    Used for the dashboard forecast KPI cards.
    """
    segments = db.execute(text(
        "SELECT id, name, road_class, health_score, last_maintained FROM road_segments LIMIT 100"
    )).fetchall()

    counts = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0}
    for seg in segments:
        score = float(seg.health_score or 70)
        # Quick estimate: project 30 days using simple decay
        projected = max(0, score - random.uniform(3, 15))
        cat = score_to_category(projected)
        counts[cat] += 1

    return {
        "total_segments": len(segments),
        "risk_counts":    counts,
        "critical_pct":   round(counts["Critical"] / max(len(segments), 1) * 100, 1),
    }


@router.get("/segments")
def forecast_all_segments(limit: int = 50, db: Session = Depends(get_db)):
    """
    Return 30-day deterioration forecast for all road segments.
    This powers the Forecast page table.
    """
    segments = db.execute(text("""
        SELECT id, name, road_class, health_score, last_maintained, last_inspected
        FROM road_segments
        ORDER BY health_score ASC
        LIMIT :limit
    """), {"limit": limit}).fetchall()

    results = []
    for seg in segments:
        features = _build_segment_features(seg, db)
        prediction = predict_segment(**features)

        results.append({
            "segment_id":      seg.id,
            "segment_name":    seg.name or f"Segment #{seg.id}",
            "road_class":      seg.road_class,
            "current_score":   prediction["current_score"],
            "predicted_score": prediction["predicted_score"],
            "score_change":    prediction["score_change"],
            "risk_category":   prediction["risk_category"],
            "urgency":         prediction["urgency"],
            "color":           prediction["color"],
            "top_drivers":     prediction["top_drivers"],
            "model_used":      prediction["model_used"],
        })

    # Sort: most at-risk first
    results.sort(key=lambda r: r["predicted_score"])

    return {
        "forecast_horizon_days": 30,
        "total_segments":        len(results),
        "segments":              results,
    }


@router.get("/segment/{segment_id}")
def forecast_single(segment_id: int, db: Session = Depends(get_db)):
    """Detailed 30-day forecast for one specific road segment."""
    seg = db.execute(text(
        "SELECT id, name, road_class, health_score, last_maintained FROM road_segments WHERE id = :id"
    ), {"id": segment_id}).first()

    if not seg:
        raise HTTPException(404, f"Segment {segment_id} not found")

    features   = _build_segment_features(seg, db)
    prediction = predict_segment(**features)

    # Generate 30-day score curve for chart
    curve = []
    score = features["current_score"]
    for day in range(31):
        curve.append({"day": day, "score": round(score, 1)})
        # Simple linear interpolation for curve shape
        daily_drop = (features["current_score"] - prediction["predicted_score"]) / 30
        score = max(0, score - daily_drop * (1 + day / 60))

    return {
        "segment_id":   segment_id,
        "segment_name": seg.name or f"Segment #{segment_id}",
        "road_class":   seg.road_class,
        **prediction,
        "forecast_curve": curve,
        "input_features": {
            "crack_density":          round(features["crack_density"], 2),
            "pothole_count":          features["pothole_count"],
            "rainfall_30d_mm":        round(features["rainfall_30d_mm"], 1),
            "road_age_years":         features["road_age_years"],
            "days_since_maintenance": int(features["days_since_maintenance"]),
        },
    }


@router.post("/predict")
def predict_custom(req: PredictRequest):
    """
    Predict deterioration with fully custom inputs.
    Used for testing and the demo's 'what-if' scenario.
    """
    result = predict_segment(
        current_score          = req.current_score,
        score_7d_ago           = req.score_7d_ago,
        score_30d_ago          = req.score_30d_ago,
        crack_density          = req.crack_density,
        pothole_count          = req.pothole_count,
        rainfall_7d_mm         = req.rainfall_7d_mm,
        rainfall_30d_mm        = req.rainfall_30d_mm,
        road_age_years         = req.road_age_years,
        traffic_volume         = req.traffic_volume,
        days_since_maintenance = req.days_since_maintenance,
        road_type              = req.road_type,
    )
    return result
