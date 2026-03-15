"""
Admin / Rules Inspection Routes (scaffold).

GET /api/rules/red-flags  — List all red-flag rules
GET /api/rules/domains    — List symptom domains
GET /api/health           — Health check
"""

from __future__ import annotations

import json
from pathlib import Path
from fastapi import APIRouter

from app.config import settings

router = APIRouter(tags=["admin"])


@router.get("/api/health")
async def health_check():
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.app_version,
    }


@router.get("/api/rules/red-flags")
async def list_red_flags():
    path = settings.rules_dir / "red_flags.json"
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    rules = data.get("rules", [])
    return {
        "count": len(rules),
        "rules": [
            {"id": r["id"], "name": r["name"], "severity": r["severity"]}
            for r in rules
        ],
    }


@router.get("/api/rules/domains")
async def list_domains():
    path = settings.rules_dir / "symptom_domains.json"
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    domains = data.get("domains", {})
    return {
        "count": len(domains),
        "domains": [
            {
                "key": k,
                "label": v.get("label", k),
                "entry_symptoms": v.get("entry_symptoms", []),
                "question_count": len(v.get("questions", [])),
            }
            for k, v in domains.items()
        ],
    }
