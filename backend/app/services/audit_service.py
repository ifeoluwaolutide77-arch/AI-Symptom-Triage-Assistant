"""
Audit Event Logger.

Records all clinically relevant events for traceability.
In the MVP this logs to an in-memory store + structured log output.
In production, this would write to a persistent database.
"""

from __future__ import annotations

import logging
from datetime import datetime
from uuid import uuid4

from app.schemas.audit import AuditEvent, AuditEventType

logger = logging.getLogger(__name__)

_audit_store: list[AuditEvent] = []


def log_event(
    session_id: str,
    event_type: AuditEventType,
    payload: dict | None = None,
    actor: str = "system",
    notes: str = "",
) -> AuditEvent:
    event = AuditEvent(
        event_id=uuid4().hex[:12],
        session_id=session_id,
        event_type=event_type,
        timestamp=datetime.utcnow(),
        payload=payload or {},
        actor=actor,
        notes=notes,
    )
    _audit_store.append(event)
    logger.info(
        "AUDIT | %s | session=%s | type=%s | %s",
        event.event_id,
        session_id,
        event_type.value,
        notes or "—",
    )
    return event


def get_session_events(session_id: str) -> list[AuditEvent]:
    return [e for e in _audit_store if e.session_id == session_id]


def get_all_events() -> list[AuditEvent]:
    return list(_audit_store)
