"""
services/geo.py - Geospatial helper functions
Converts between coordinate formats and builds GeoJSON responses.
"""
from typing import List, Optional


def point_to_wkt(lat: float, lng: float) -> str:
    """Convert lat/lng to PostGIS WKT POINT format."""
    return f"SRID=4326;POINT({lng} {lat})"


def defect_to_geojson_feature(defect) -> dict:
    """Convert a Defect ORM object to a GeoJSON Feature."""
    # Extract lat/lng from PostGIS geometry
    # geoalchemy2 returns WKBElement; we use shapely to parse
    from shapely import wkb
    geom = wkb.loads(bytes(defect.location.data))

    return {
        "type": "Feature",
        "geometry": {
            "type": "Point",
            "coordinates": [geom.x, geom.y],  # [lng, lat] — GeoJSON standard
        },
        "properties": {
            "id":            defect.id,
            "class":         defect.defect_class,
            "severity":      defect.severity_score,
            "label":         get_severity_label(defect.severity_score),
            "confidence":    defect.confidence,
            "image_url":     defect.image_url,
            "detected_at":   defect.detected_at.isoformat() if defect.detected_at else None,
            "reported_by":   defect.reported_by,
            "status":        defect.status,
        },
    }


def defects_to_geojson(defects: list) -> dict:
    """Convert a list of Defect ORM objects to a GeoJSON FeatureCollection."""
    return {
        "type": "FeatureCollection",
        "features": [defect_to_geojson_feature(d) for d in defects],
    }


def get_severity_label(score: float) -> str:
    if score >= 91: return "Emergency"
    if score >= 76: return "Critical"
    if score >= 61: return "High"
    if score >= 41: return "Moderate"
    if score >= 21: return "Low"
    return "Monitor"


def get_severity_color(score: float) -> str:
    """Return hex color for map marker based on severity."""
    if score >= 76: return "#DC2626"   # red
    if score >= 61: return "#EA580C"   # orange
    if score >= 41: return "#CA8A04"   # yellow
    if score >= 21: return "#16A34A"   # green
    return "#6B7280"                   # gray
