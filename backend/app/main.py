"""
main.py - FastAPI Application Entry Point
UPDATED in Step 5: Added predictions router
"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.database import check_db_connection
from app.api import detection, reports, dashboard, routing, predictions

app = FastAPI(
    title="RoadSense AI",
    description="AI-Powered Real-Time Road Damage Detection & Maintenance Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(detection.router)
app.include_router(reports.router)
app.include_router(dashboard.router)
app.include_router(routing.router)
app.include_router(predictions.router)   # ← NEW in Step 5

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

@app.on_event("startup")
async def startup():
    print("🚀 RoadSense AI Backend starting...")
    check_db_connection()
    print("✅ Backend ready at http://localhost:8000")
    print("📖 API docs at  http://localhost:8000/docs")

@app.get("/health")
def health():
    return {"status": "ok", "service": "RoadSense AI Backend"}

@app.get("/")
def root():
    return {"message": "Welcome to RoadSense AI API", "docs": "http://localhost:8000/docs", "version": "1.0.0"}
