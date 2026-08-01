"""
services/forecast.py — Deterioration Prediction Service
"""
import os, pickle, json
import numpy as np

BASE_DIR      = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_PATH    = os.path.join(BASE_DIR, os.getenv("FORECAST_MODEL_PATH", "ml/models/xgb_forecast.pkl"))
METADATA_PATH = MODEL_PATH.replace(".pkl", "_metadata.json")

_model = None
_metadata = None
_features = None

def _load_model():
    global _model, _metadata, _features
    if _model is not None:
        return True
    if not os.path.exists(MODEL_PATH):
        return False
    with open(MODEL_PATH, "rb") as f:
        _model = pickle.load(f)
    if os.path.exists(METADATA_PATH):
        with open(METADATA_PATH) as f:
            _metadata = json.load(f)
        _features = _metadata.get("features", [])
    print(f"✅ Forecast model loaded")
    return True

def score_to_category(s):
    if s < 30: return "Critical"
    if s < 50: return "High"
    if s < 70: return "Medium"
    return "Low"

def score_to_urgency(s):
    if s < 30: return "Repair within 7 days"
    if s < 50: return "Repair within 30 days"
    if s < 70: return "Schedule within 90 days"
    return "Routine monitoring"

def score_to_color(s):
    if s < 30: return "#dc2626"
    if s < 50: return "#ea580c"
    if s < 70: return "#ca8a04"
    return "#16a34a"

def predict_segment(
    current_score, score_7d_ago, score_30d_ago,
    crack_density, pothole_count,
    rainfall_7d_mm, rainfall_30d_mm,
    road_age_years, traffic_volume,
    days_since_maintenance, road_type="urban_arterial",
):
    score_velocity_7d  = (current_score - score_7d_ago)  / 7
    score_velocity_30d = (current_score - score_30d_ago) / 30
    rain_intensity_idx = rainfall_7d_mm * 0.6 + rainfall_30d_mm * 0.4
    deterioration_pressure = (
        0.30 * min(1, crack_density / 15) +
        0.25 * min(1, pothole_count / 8) +
        0.20 * min(1, rain_intensity_idx / 500) +
        0.15 * min(1, road_age_years / 25) +
        0.10 * min(1, days_since_maintenance / 365)
    )
    road_types_all = ["local", "national_highway", "state_highway", "urban_arterial"]
    road_type_ohe  = {f"road_{rt}": int(road_type == rt) for rt in road_types_all}

    feature_values = {
        "current_score": current_score, "score_7d_ago": score_7d_ago,
        "score_30d_ago": score_30d_ago, "score_velocity_7d": score_velocity_7d,
        "score_velocity_30d": score_velocity_30d, "crack_density": crack_density,
        "pothole_count": float(pothole_count), "rainfall_7d_mm": rainfall_7d_mm,
        "rainfall_30d_mm": rainfall_30d_mm, "rain_intensity_idx": rain_intensity_idx,
        "road_age_years": road_age_years, "traffic_volume": traffic_volume,
        "days_since_maintenance": days_since_maintenance,
        "deterioration_pressure": deterioration_pressure,
        "score_normalized": current_score / 100,
        **road_type_ohe,
    }

    loaded = _load_model()
    if loaded and _features:
        X = np.array([[feature_values.get(f, 0.0) for f in _features]])
        predicted = float(np.clip(_model.predict(X)[0], 0, 100))
    else:
        daily = 0.3 * (1 + road_age_years/20) * (1 + rainfall_30d_mm/200)
        predicted = max(0, current_score - daily * 30)

    predicted = round(predicted, 1)
    drivers = []
    if score_velocity_30d < -0.3:
        drivers.append({"factor":"Accelerating Deterioration","detail":f"Score falling {abs(score_velocity_30d):.2f} pts/day","impact":"high"})
    if rainfall_30d_mm > 100:
        drivers.append({"factor":"Heavy Rainfall","detail":f"{rainfall_30d_mm:.0f}mm last 30 days","impact":"high" if rainfall_30d_mm>200 else "medium"})
    if road_age_years > 15:
        drivers.append({"factor":"Aged Pavement","detail":f"{road_age_years:.0f} years old","impact":"medium"})
    if days_since_maintenance > 180:
        drivers.append({"factor":"Deferred Maintenance","detail":f"No maintenance in {int(days_since_maintenance)} days","impact":"medium"})
    if pothole_count > 3:
        drivers.append({"factor":"High Pothole Count","detail":f"{pothole_count} potholes","impact":"high"})
    if not drivers:
        drivers.append({"factor":"Normal Aging","detail":"No major risk factors","impact":"low"})

    return {
        "current_score":   round(current_score, 1),
        "predicted_score": predicted,
        "score_change":    round(predicted - current_score, 1),
        "risk_category":   score_to_category(predicted),
        "urgency":         score_to_urgency(predicted),
        "color":           score_to_color(predicted),
        "model_used":      "xgboost" if loaded else "physics_fallback",
        "top_drivers":     drivers[:3],
    }

def get_model_info():
    _load_model()
    if _metadata:
        return {"loaded": True, "trained_at": _metadata.get("trained_at","?"),
                "n_training": _metadata.get("n_training",0), "metrics": _metadata.get("metrics",{})}
    return {"loaded": False, "message": "Run scripts 6 and 7 to train the model."}
