"""
services/severity.py - Severity Scoring Engine
UPDATED: matches your 7-class dataset from data.yaml
"""

# Base severity scores for each of YOUR 7 classes
CLASS_BASE_SCORES = {
    "pothole":               85,
    "alligator_cracking":    75,
    "rutting":               70,
    "edge_cracking":         65,
    "longitudinal_cracking": 60,
    "transverse_cracking":   55,
    "patching":              30,   # patching = already repaired, low urgency
}

ROAD_TYPE_MULTIPLIERS = {
    "national_highway": 1.00,
    "state_highway":    0.85,
    "urban_arterial":   0.75,
    "local":            0.55,
}

def get_severity_label(score: float) -> str:
    if score >= 91: return "Emergency"
    if score >= 76: return "Critical"
    if score >= 61: return "High"
    if score >= 41: return "Moderate"
    if score >= 21: return "Low"
    return "Monitor"


def compute_severity(
    defect_class: str,
    bbox_width: float,
    bbox_height: float,
    image_width: float,
    image_height: float,
    road_class: str = "urban_arterial",
    confidence: float = 1.0,
) -> dict:
    bbox_area  = bbox_width * bbox_height
    image_area = image_width * image_height
    area_ratio = bbox_area / image_area
    size_score = min(100.0, area_ratio * 1000)

    class_score    = CLASS_BASE_SCORES.get(defect_class, 50)
    road_mult      = ROAD_TYPE_MULTIPLIERS.get(road_class, 0.75)
    road_score     = class_score * road_mult

    raw_score      = 0.25 * size_score + 0.45 * class_score + 0.30 * road_score
    adjusted_score = raw_score * (0.5 + 0.5 * confidence)
    final_score    = round(min(100.0, max(0.0, adjusted_score)), 2)

    return {
        "score":       final_score,
        "label":       get_severity_label(final_score),
        "bbox_ratio":  round(area_ratio, 4),
        "size_score":  round(size_score, 2),
        "class_score": class_score,
        "road_score":  round(road_score, 2),
    }
