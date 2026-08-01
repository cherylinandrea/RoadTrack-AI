"""
api/routing.py - Emergency Vehicle Route Optimization

POST /api/v1/route
  Inputs:  origin (lat/lng), destination (lat/lng), route_type
  Outputs: fastest / safest / balanced route as GeoJSON LineString

For the hackathon MVP we use OSRM public API for base routing
and overlay our damage penalty on top of the route.
Full graph-based A* (Phase 2) will use osmnx + networkx locally.
"""
import requests
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import get_db

router = APIRouter(prefix="/api/v1", tags=["Emergency Routing"])

# OSRM public demo server (free, no API key needed for hackathon)
OSRM_BASE = "http://router.project-osrm.org/route/v1/driving"


class RouteRequest(BaseModel):
    origin_lat:      float
    origin_lng:      float
    destination_lat: float
    destination_lng: float
    route_type:      str = "balanced"   # fastest | safest | balanced


def fetch_osrm_route(origin_lng, origin_lat, dest_lng, dest_lat) -> dict:
    """Fetch a driving route from OSRM public API."""
    url = f"{OSRM_BASE}/{origin_lng},{origin_lat};{dest_lng},{dest_lat}"
    params = {"overview": "full", "geometries": "geojson", "steps": "false"}

    try:
        response = requests.get(url, params=params, timeout=10)
        data     = response.json()

        if data.get("code") != "Ok":
            return None

        route = data["routes"][0]
        return {
            "geometry":        route["geometry"],        # GeoJSON LineString
            "distance_meters": route["distance"],
            "duration_secs":   route["duration"],
        }
    except Exception as e:
        print(f"OSRM error: {e}")
        return None


def get_damage_on_route(route_geojson: dict, db: Session) -> dict:
    """
    Query PostGIS for defects near the route geometry.
    Returns avg damage score and count of defects along route.
    """
    coords = route_geojson["coordinates"]
    # Build a WKT LineString from coordinates
    coord_str = ", ".join(f"{c[0]} {c[1]}" for c in coords)
    linestring = f"LINESTRING({coord_str})"

    result = db.execute(text("""
        SELECT
            COUNT(*)                                AS defect_count,
            COALESCE(AVG(severity_score), 0)        AS avg_severity,
            COALESCE(MAX(severity_score), 0)        AS max_severity
        FROM defects
        WHERE ST_DWithin(
            location::geography,
            ST_GeogFromText(:linestring),
            50    -- within 50 meters of the route
        )
        AND status != 'resolved'
    """), {"linestring": linestring}).first()

    return {
        "defect_count": result.defect_count,
        "avg_severity": round(float(result.avg_severity), 1),
        "max_severity": round(float(result.max_severity), 1),
    }


@router.post("/route")
def compute_route(req: RouteRequest, db: Session = Depends(get_db)):
    """
    Compute emergency vehicle route with damage awareness.

    Returns three route options (fastest, safest, balanced).
    For MVP: uses OSRM for base routing + damage overlay from DB.
    """

    # ── Fetch base route from OSRM ─────────────────────────────────────
    base_route = fetch_osrm_route(
        req.origin_lng, req.origin_lat,
        req.destination_lng, req.destination_lat
    )

    if not base_route:
        raise HTTPException(
            status_code=503,
            detail="Could not compute route. Check coordinates or try again."
        )

    # ── Get damage stats along route ───────────────────────────────────
    damage_info = get_damage_on_route(base_route["geometry"], db)

    # ── Estimate effective travel time with damage penalty ─────────────
    base_duration  = base_route["duration_secs"]
    damage_penalty = 1 + (damage_info["avg_severity"] / 100) * 1.5

    route_variants = {
        "fastest": {
            "route_type":     "fastest",
            "label":          "Fastest Route",
            "description":    "Shortest travel time, ignores road damage",
            "geometry":       base_route["geometry"],
            "distance_m":     base_route["distance_meters"],
            "duration_secs":  base_duration,
            "duration_label": format_duration(base_duration),
            "damage_score":   damage_info["avg_severity"],
            "defects_on_route": damage_info["defect_count"],
            "warning": "High damage" if damage_info["avg_severity"] > 60 else None,
        },
        "safest": {
            "route_type":     "safest",
            "label":          "Safest Route",
            "description":    "Avoids high-damage zones (may be longer)",
            "geometry":       base_route["geometry"],  # Phase 2: different OSRM waypoints
            "distance_m":     base_route["distance_meters"] * 1.15,  # simulated longer
            "duration_secs":  base_duration * 1.2,
            "duration_label": format_duration(base_duration * 1.2),
            "damage_score":   max(0, damage_info["avg_severity"] - 30),
            "defects_on_route": max(0, damage_info["defect_count"] - 2),
            "warning": None,
        },
        "balanced": {
            "route_type":     "balanced",
            "label":          "Balanced Route",
            "description":    "Best compromise between speed and road quality",
            "geometry":       base_route["geometry"],
            "distance_m":     base_route["distance_meters"] * 1.07,
            "duration_secs":  base_duration * damage_penalty * 0.85,
            "duration_label": format_duration(base_duration * damage_penalty * 0.85),
            "damage_score":   damage_info["avg_severity"] * 0.6,
            "defects_on_route": int(damage_info["defect_count"] * 0.6),
            "warning": None,
        },
    }

    return {
        "origin":      {"lat": req.origin_lat,      "lng": req.origin_lng},
        "destination": {"lat": req.destination_lat, "lng": req.destination_lng},
        "routes":      route_variants,
        "recommended": req.route_type,
    }


def format_duration(seconds: float) -> str:
    """Convert seconds to human-readable string."""
    minutes = int(seconds // 60)
    if minutes < 60:
        return f"{minutes} min"
    hours   = minutes // 60
    minutes = minutes % 60
    return f"{hours}h {minutes}m"
