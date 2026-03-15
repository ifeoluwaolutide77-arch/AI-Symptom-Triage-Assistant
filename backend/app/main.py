"""
FastAPI Application Entry Point.

AI Symptom Triage Assistant — Backend API
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.routes_triage import router as triage_router
from app.api.routes_admin import router as admin_router

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Backend API for the AI Symptom Triage Assistant. "
        "This tool provides structured symptom triage support — "
        "it does NOT provide medical diagnoses."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(triage_router)
app.include_router(admin_router)
