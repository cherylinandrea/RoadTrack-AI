"""
api/reports.py - Citizen reporting + defect query endpoints

GET  /api/v1/defects          - List all defects (with filters)
GET  /api/v1/defects/{id}     - Single defect details
GET  /api/v1/geojson          - All defects as GeoJSON (for Leaflet map)
GET  /api/v1/heatmap          - Defect data for heatmap layer
POST /api/v1/reports          - Citizen submits a road damage report
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, Form
from sqlalchemy.orm import Session
from sqlalchemy import text
import uuid, os

from app.database import get_db
from app.models.defect import Defect
from app.services.geo import defects_to_geojson, get_severity_color, get_severity_label
from app.services.yolo_service import predict_from_bytes
from app.services.severity import compute_severity
from app.services.geo import point_to_wkt

router = APIRouter(prefix="/api/v1", tags=["Reports & Defects"])

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")


@router.get("/defects")
def list_defects(
    status:         Optional[str]   = None,
    min_severity:   Optional[float] = None,
    defect_class:   Optional[str]   = None,
    limit:          int             = 100,
    db:             Session         = Depends(get_db),
):
    """List defects with optional filters."""
    query = db.query(Defect)

    if status:
        query = query.filter(Defect.status == status)
    if min_severity is not None:
        query = query.filter(Defect.severity_score >= min_severity)
    if defect_class:
        query = query.filter(Defect.defect_class == defect_class)

    defects = query.order_by(Defect.severity_score.desc()).limit(limit).all()

    return {
        "total": len(defects),
        "defects": [
            {
                "id":            d.id,
                "class":         d.defect_class,
                "severity":      d.severity_score,
                "label":         get_severity_label(d.severity_score),
                "color":         get_severity_color(d.severity_score),
                "confidence":    d.confidence,
                "image_url":     d.image_url,
                "status":        d.status,
                "reported_by":   d.reported_by,
                "detected_at":   d.detected_at.isoformat() if d.detected_at else None,
            }
            for d in defects
        ],
    }


@router.get("/defects/{defect_id}")
def get_defect(defect_id: int, db: Session = Depends(get_db)):
    """Get a single defect by ID."""
    defect = db.query(Defect).filter(Defect.id == defect_id).first()
    if not defect:
        raise HTTPException(status_code=404, detail="Defect not found")

    # Get coordinates from PostGIS
    result = db.execute(
        text("SELECT ST_Y(location::geometry) as lat, ST_X(location::geometry) as lng FROM defects WHERE id = :id"),
        {"id": defect_id}
    ).first()

    return {
        "id":            defect.id,
        "class":         defect.defect_class,
        "severity":      defect.severity_score,
        "label":         get_severity_label(defect.severity_score),
        "confidence":    defect.confidence,
        "image_url":     defect.image_url,
        "status":        defect.status,
        "reported_by":   defect.reported_by,
        "detected_at":   defect.detected_at.isoformat() if defect.detected_at else None,
        "lat":           result.lat if result else None,
        "lng":           result.lng if result else None,
    }


@router.get("/geojson")
def get_geojson(
    min_severity: Optional[float] = None,
    status:       Optional[str]   = "open",
    db:           Session         = Depends(get_db),
):
    """
    Return all defects as GeoJSON FeatureCollection.
    This is what Leaflet.js consumes to draw markers on the map.
    """
    filters = "WHERE 1=1"
    params  = {}

    if min_severity is not None:
        filters += " AND severity_score >= :min_sev"
        params["min_sev"] = min_severity
    if status:
        filters += " AND status = :status"
        params["status"] = status

    rows = db.execute(text(f"""
        SELECT
            id,
            defect_class,
            severity_score,
            confidence,
            image_url,
            status,
            reported_by,
            detected_at,
            ST_Y(location::geometry) as lat,
            ST_X(location::geometry) as lng
        FROM defects
        {filters}
        ORDER BY severity_score DESC
        LIMIT 500
    """), params).fetchall()

    features = []
    for r in rows:
        features.append({
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [r.lng, r.lat],
            },
            "properties": {
                "id":          r.id,
                "class":       r.defect_class,
                "severity":    r.severity_score,
                "label":       get_severity_label(r.severity_score),
                "color":       get_severity_color(r.severity_score),
                "image_url":   r.image_url,
                "status":      r.status,
                "detected_at": r.detected_at.isoformat() if r.detected_at else None,
            },
        })

    return {"type": "FeatureCollection", "features": features}


@router.get("/heatmap")
def get_heatmap_data(db: Session = Depends(get_db)):
    """
    Return defect locations + severity for Leaflet heatmap layer.
    Format: list of [lat, lng, intensity]
    """
    rows = db.execute(text("""
        SELECT
            ST_Y(location::geometry) as lat,
            ST_X(location::geometry) as lng,
            severity_score
        FROM defects
        WHERE status != 'resolved'
    """)).fetchall()

    return {
        "points": [
            [r.lat, r.lng, r.severity_score / 100.0]  # intensity 0–1
            for r in rows
        ]
    }


@router.post("/reports")
async def citizen_report(
    image:       UploadFile = File(...),
    lat:         float      = Form(...),
    lng:         float      = Form(...),
    description: str        = Form(""),
    db:          Session    = Depends(get_db),
):
    """
    Citizen submits a road damage report with photo + GPS location.
    AI auto-classifies the damage and creates a defect record.
    """
    image_bytes = await image.read()

    # Save image
    file_id   = str(uuid.uuid4())
    filename  = f"citizen_{file_id}.jpg"
    file_path = os.path.join(UPLOAD_DIR, filename)
    with open(file_path, "wb") as f:
        f.write(image_bytes)

    image_url = f"/uploads/{filename}"

    # Run AI classification
    yolo_result = predict_from_bytes(image_bytes)
    detections  = yolo_result["detections"]

    if not detections:
        return {
            "status":  "received",
            "message": "Photo received but no road damage was detected. Thank you for reporting.",
            "image_url": image_url,
        }

    # Take highest-confidence detection
    best = max(detections, key=lambda d: d["confidence"])
    severity = compute_severity(
        defect_class  = best["class"],
        bbox_width    = best["bbox"]["width"],
        bbox_height   = best["bbox"]["height"],
        image_width   = yolo_result["image_width"],
        image_height  = yolo_result["image_height"],
    )

    defect = Defect(
        defect_class    = best["class"],
        severity_score  = severity["score"],
        confidence      = best["confidence"],
        bbox_area_ratio = severity["bbox_ratio"],
        image_url       = image_url,
        location        = point_to_wkt(lat, lng),
        reported_by     = "citizen",
        status          = "open",
        notes           = description,
    )
    db.add(defect)
    db.commit()
    db.refresh(defect)

    return {
        "status":     "classified",
        "defect_id":  defect.id,
        "class":      best["class"],
        "severity":   severity["score"],
        "label":      severity["label"],
        "image_url":  image_url,
        "message":    f"Your report has been classified as {best['class'].replace('_', ' ').title()} "
                      f"with {severity['label']} severity. Thank you!",
    }
