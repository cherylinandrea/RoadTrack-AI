"""
models/defect.py - SQLAlchemy ORM model for road defects
Every pothole / crack detected is stored as a Defect row
"""
from sqlalchemy import Column, BigInteger, String, Float, Text, DateTime, func
from geoalchemy2 import Geometry
from app.database import Base


class Defect(Base):
    __tablename__ = "defects"

    id              = Column(BigInteger, primary_key=True, index=True)
    segment_id      = Column(BigInteger, nullable=True)
    defect_class    = Column(String(50), nullable=False)   # pothole, longitudinal_crack, etc.
    severity_score  = Column(Float, nullable=False)         # 0–100
    confidence      = Column(Float)                         # YOLO confidence 0–1
    bbox_area_ratio = Column(Float)                         # how much of image frame it covers
    image_url       = Column(Text)
    thumbnail_url   = Column(Text)
    location        = Column(Geometry("POINT", srid=4326), nullable=False)
    detected_at     = Column(DateTime, server_default=func.now())
    reported_by     = Column(String(50), default="system")  # system | citizen | drone
    status          = Column(String(30), default="open")    # open | assigned | resolved
    resolved_at     = Column(DateTime, nullable=True)
    notes           = Column(Text, nullable=True)
