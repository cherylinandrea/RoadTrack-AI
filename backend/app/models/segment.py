"""
models/segment.py - SQLAlchemy ORM model for road segments
Road segments come from OpenStreetMap (or manual entry for the hackathon)
"""
from sqlalchemy import Column, BigInteger, String, Float, Integer, DateTime, func
from geoalchemy2 import Geometry
from app.database import Base


class RoadSegment(Base):
    __tablename__ = "road_segments"

    id              = Column(BigInteger, primary_key=True, index=True)
    osm_id          = Column(BigInteger, nullable=True)
    name            = Column(String(255))
    road_class      = Column(String(50))     # national_highway, urban_arterial, local
    lanes           = Column(Integer, default=2)
    geometry        = Column(Geometry("LINESTRING", srid=4326))
    health_score    = Column(Float, default=100.0)  # 0–100, starts at 100
    last_inspected  = Column(DateTime, nullable=True)
    last_maintained = Column(DateTime, nullable=True)
    created_at      = Column(DateTime, server_default=func.now())
