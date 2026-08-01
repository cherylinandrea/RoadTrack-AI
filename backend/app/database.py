"""
database.py - Database connection and session management
This file connects FastAPI to PostgreSQL + PostGIS
"""
import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base

# Read database URL from environment variable
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://roadsense:roadsense123@localhost:5432/roadsense"
)

# Create the SQLAlchemy engine (connection pool)
engine = create_engine(DATABASE_URL, echo=False, pool_pre_ping=True)

# SessionLocal is used to create database sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all ORM models
Base = declarative_base()


def get_db():
    """
    FastAPI dependency - gives each request its own DB session,
    then closes it when the request is done.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_db_connection():
    """Test database connectivity on startup."""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT PostGIS_Version()"))
            version = result.scalar()
            print(f"✅ PostgreSQL + PostGIS connected: {version}")
            return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False
