from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, Field


class ConsultationSummary(BaseModel):
    """Exportable summary of the entire triage session."""

    session_id: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    patient_context: dict = Field(default_factory=dict)
    presenting_symptoms: list[dict] = Field(default_factory=list)
    follow_up_responses: list[dict] = Field(default_factory=list)

    assessment_overview: str = ""
    possible_conditions: list[dict] = Field(default_factory=list)

    red_flags_identified: list[dict] = Field(default_factory=list)
    red_flags_absent: bool = True

    triage_disposition: dict = Field(default_factory=dict)

    otc_suggestions: list[dict] = Field(default_factory=list)
    supportive_care: list[str] = Field(default_factory=list)

    safety_net_advice: list[str] = Field(default_factory=list)

    ai_explanation: str = ""

    disclaimer: str = (
        "IMPORTANT: This summary is produced by an automated symptom triage "
        "support tool. It does NOT constitute a medical diagnosis, prescription, "
        "or definitive clinical recommendation. The information provided is "
        "intended to support — not replace — professional clinical judgement. "
        "Always seek advice from a qualified healthcare professional."
    )
