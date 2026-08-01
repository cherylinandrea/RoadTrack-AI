"""
api/dashboard.py - Dashboard KPI and analytics endpoints

GET /api/v1/dashboard/overview    - Top-level KPIs
GET /api/v1/dashboard/by-class    - Defect count by type (for donut chart)
GET /api/v1/dashboard/trend       - Daily defect trend (for line chart)
GET /api/v1/dashboard/top-roads   - Worst road segments
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import get_db

router = APIRouter(prefix="/api/v1/dashboard", tags=["Dashboard"])


@router.get("/overview")
def overview(db: Session = Depends(get_db)):
    """Main dashboard KPI cards."""
    result = db.execute(text("""
        SELECT
            COUNT(*)                                         AS total_defects,
            COUNT(*) FILTER (WHERE severity_score >= 76)    AS critical_defects,
            COUNT(*) FILTER (WHERE status = 'open')         AS open_defects,
            COUNT(*) FILTER (WHERE status = 'resolved')     AS resolved_defects,
            ROUND(AVG(severity_score)::numeric, 1)          AS avg_severity,
            COUNT(*) FILTER (WHERE detected_at >= NOW() - INTERVAL '24 hours') AS detected_today
        FROM defects
    """)).first()

    # City road health score: inverse of average severity (higher is better)
    avg_sev = float(result.avg_severity or 0)
    city_health = round(max(0, 100 - avg_sev), 1)

    return {
        "total_defects":    result.total_defects,
        "critical_defects": result.critical_defects,
        "open_defects":     result.open_defects,
        "resolved_defects": result.resolved_defects,
        "avg_severity":     float(result.avg_severity or 0),
        "detected_today":   result.detected_today,
        "city_health_score": city_health,
    }


@router.get("/by-class")
def by_class(db: Session = Depends(get_db)):
    """Defect count by class — used for donut/pie chart."""
    rows = db.execute(text("""
        SELECT
            defect_class,
            COUNT(*) as count,
            ROUND(AVG(severity_score)::numeric, 1) as avg_severity
        FROM defects
        GROUP BY defect_class
        ORDER BY count DESC
    """)).fetchall()

    return {
        "data": [
            {
                "class":        r.defect_class,
                "label":        r.defect_class.replace("_", " ").title(),
                "count":        r.count,
                "avg_severity": float(r.avg_severity or 0),
            }
            for r in rows
        ]
    }


@router.get("/trend")
def trend(days: int = 30, db: Session = Depends(get_db)):
    """Daily defect count trend — used for line chart."""
    rows = db.execute(text("""
        SELECT
            DATE(detected_at)           AS day,
            COUNT(*)                    AS count,
            ROUND(AVG(severity_score)::numeric, 1) AS avg_severity
        FROM defects
        WHERE detected_at >= NOW() - INTERVAL ':days days'
        GROUP BY DATE(detected_at)
        ORDER BY day ASC
    """.replace(":days", str(days)))).fetchall()

    return {
        "days":  days,
        "trend": [
            {
                "date":         r.day.isoformat(),
                "count":        r.count,
                "avg_severity": float(r.avg_severity or 0),
            }
            for r in rows
        ],
    }


@router.get("/top-roads")
def top_damaged_roads(limit: int = 10, db: Session = Depends(get_db)):
    """Top N most damaged road segments."""
    rows = db.execute(text("""
        SELECT
            rs.id,
            rs.name,
            rs.road_class,
            rs.health_score,
            COUNT(d.id)                         AS defect_count,
            ROUND(MAX(d.severity_score)::numeric, 1) AS max_severity,
            ROUND(AVG(d.severity_score)::numeric, 1) AS avg_severity
        FROM road_segments rs
        LEFT JOIN defects d ON d.segment_id = rs.id
        GROUP BY rs.id, rs.name, rs.road_class, rs.health_score
        ORDER BY defect_count DESC, avg_severity DESC
        LIMIT :limit
    """), {"limit": limit}).fetchall()

    return {
        "roads": [
            {
                "id":           r.id,
                "name":         r.name,
                "road_class":   r.road_class,
                "health_score": float(r.health_score or 100),
                "defect_count": r.defect_count,
                "max_severity": float(r.max_severity or 0),
                "avg_severity": float(r.avg_severity or 0),
            }
            for r in rows
        ]
    }
