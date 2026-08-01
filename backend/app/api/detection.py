"""
api/detection.py - Road damage detection endpoint

POST /api/v1/detect
  - Accepts: image file upload + GPS coordinates
  - Returns: detected defects with severity scores
  - Also saves to database if coordinates are provided
"""
import os
import uuid
from fastapi import APIRouter, File, UploadFile, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import get_db
from app.services.yolo_service import predict_from_bytes
from app.services.severity import compute_severity
from app.services.geo import point_to_wkt, get_severity_color
from app.models.defect import Defect

router = APIRouter(prefix="/api/v1", tags=["Detection"])

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/detect")
async def detect_damage(
    image:       UploadFile = File(..., description="Road image (JPG/PNG)"),
    lat:         float      = Form(None, description="Latitude of photo location"),
    lng:         float      = Form(None, description="Longitude of photo location"),
    road_class:  str        = Form("urban_arterial", description="Road type"),
    reported_by: str        = Form("system"),
    db:          Session    = Depends(get_db),
):
    """
    Detect road damage in an uploaded image.
    Returns list of detected defects with severity scores.
    Optionally saves to database if GPS coordinates are provided.
    """

    # ── 1. Validate file type ─────────────────────────────────────────
    if image.content_type not in ["image/jpeg", "image/png", "image/jpg"]:
        raise HTTPException(status_code=400, detail="Only JPG and PNG images are accepted")

    # ── 2. Read image bytes ───────────────────────────────────────────
    image_bytes = await image.read()
    if len(image_bytes) > 20 * 1024 * 1024:  # 20MB limit
        raise HTTPException(status_code=400, detail="Image too large. Maximum 20MB.")

    # ── 3. Save image to uploads folder ──────────────────────────────
    file_id   = str(uuid.uuid4())
    filename  = f"{file_id}.jpg"
    file_path = os.path.join(UPLOAD_DIR, filename)

    with open(file_path, "wb") as f:
        f.write(image_bytes)

    image_url = f"/uploads/{filename}"

    # ── 4. Run YOLO detection ─────────────────────────────────────────
    yolo_result = predict_from_bytes(image_bytes)
    detections  = yolo_result["detections"]
    img_w       = yolo_result["image_width"]
    img_h       = yolo_result["image_height"]

    # ── 5. Compute severity for each detection ────────────────────────
    enriched = []
    saved_ids = []

    for det in detections:
        bbox     = det["bbox"]
        severity = compute_severity(
            defect_class  = det["class"],
            bbox_width    = bbox["width"],
            bbox_height   = bbox["height"],
            image_width   = img_w,
            image_height  = img_h,
            road_class    = road_class,
            confidence    = det["confidence"],
        )

        enriched_det = {
            **det,
            "severity_score":  severity["score"],
            "severity_label":  severity["label"],
            "severity_color":  get_severity_color(severity["score"]),
            "image_url":       image_url,
            "bbox_area_ratio": severity["bbox_ratio"],
        }
        enriched.append(enriched_det)

        # ── 6. Save to DB if GPS coordinates are given ────────────────
        if lat is not None and lng is not None:
            defect = Defect(
                defect_class    = det["class"],
                severity_score  = severity["score"],
                confidence      = det["confidence"],
                bbox_area_ratio = severity["bbox_ratio"],
                image_url       = image_url,
                location        = point_to_wkt(lat, lng),
                reported_by     = reported_by,
                status          = "open",
            )
            db.add(defect)
            db.flush()  # get the ID without committing
            saved_ids.append(defect.id)
            enriched_det["defect_id"] = defect.id

    if lat is not None and lng is not None:
        db.commit()

    return {
        "status":          "success",
        "image_url":       image_url,
        "total_defects":   len(enriched),
        "detections":      enriched,
        "saved_to_db":     len(saved_ids) > 0,
        "defect_ids":      saved_ids,
        "model":           yolo_result["model_used"],
    }
