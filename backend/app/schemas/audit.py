from __future__ import annotations

from enum import Enum
from datetime import datetime
from pydantic import BaseModel, Field


class AuditEventType(str, Enum):
    SESSION_STARTED = "session_started"
    SYMPTOMS_SUBMITTED = "symptoms_submitted"
    RED_FLAG_CHECKED = "red_flag_checked"
    RED_FLAG_TRIGGERED = "red_flag_triggered"
    FOLLOW_UP_ASKED = "follow_up_asked"
    FOLLOW_UP_ANSWERED = "follow_up_answered"
    ASSESSMENT_GENERATED = "assessment_generated"
    OTC_RECOMMENDED = "otc_recommended"
    OTC_BLOCKED = "otc_blocked"
    DISPOSITION_ASSIGNED = "disposition_assigned"
    SUMMARY_EXPORTED = "summary_exported"
    AI_CALLED = "ai_called"
    AI_RESPONSE_RECEIVED = "ai_response_received"
    ERROR_OCCURRED = "error_occurred"


class AuditEvent(BaseModel):
    event_id: str
    session_id: str
    event_type: AuditEventType
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    payload: dict = Field(default_factory=dict)
    actor: str = "system"
    notes: str = ""
