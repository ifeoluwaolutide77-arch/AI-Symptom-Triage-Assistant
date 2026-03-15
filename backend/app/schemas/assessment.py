from __future__ import annotations

from enum import Enum
from pydantic import BaseModel, Field


class DispositionLevel(str, Enum):
    EMERGENCY_NOW = "emergency_now"
    URGENT_SAME_DAY = "urgent_same_day"
    CLINICIAN_REVIEW_SOON = "clinician_review_soon"
    PHARMACIST_GUIDED_SELF_CARE = "pharmacist_guided_self_care"
    SELF_CARE_WITH_WATCHFUL_WAITING = "self_care_with_watchful_waiting"


class ConditionLikelihood(str, Enum):
    HIGH = "high"
    MODERATE = "moderate"
    LOW_BUT_SERIOUS = "low_but_serious"
    POSSIBLE = "possible"


class RedFlagRule(BaseModel):
    """Deterministic red-flag rule loaded from JSON."""

    id: str
    name: str
    trigger_symptoms: list[str]
    trigger_conditions: dict = Field(default_factory=dict)
    required_all: bool = False
    severity: DispositionLevel
    user_message: str
    clinical_rationale: str
    recommended_action: str
    population_specific: list[str] = Field(
        default_factory=list,
        description="Population tags that make this rule apply, e.g. 'pregnant', 'infant'",
    )


class RedFlagResult(BaseModel):
    rule_id: str
    rule_name: str
    severity: DispositionLevel
    user_message: str
    clinical_rationale: str
    recommended_action: str
    matched_symptoms: list[str]
    matched_conditions: dict = Field(default_factory=dict)


class PossibleCondition(BaseModel):
    condition_id: str
    name: str
    likelihood: ConditionLikelihood
    reasoning: str = Field(
        ...,
        description="Plain-language explanation of why this condition is being considered",
    )
    matching_symptoms: list[str] = Field(default_factory=list)
    domain: str = ""
    is_serious: bool = False
    seek_care_note: str = ""


class TriageDisposition(BaseModel):
    level: DispositionLevel
    headline: str
    explanation: str
    safety_net_advice: list[str] = Field(default_factory=list)
    red_flags_found: list[RedFlagResult] = Field(default_factory=list)


class AssessmentResult(BaseModel):
    """Full assessment output from the orchestrator."""

    session_id: str
    disposition: TriageDisposition
    possible_conditions: list[PossibleCondition] = Field(default_factory=list)
    red_flag_results: list[RedFlagResult] = Field(default_factory=list)
    otc_suggestions: list[dict] = Field(default_factory=list)
    ai_explanation: str = ""
    disclaimer: str = (
        "This assessment is for informational and triage-support purposes only. "
        "It does not constitute a medical diagnosis. Always consult a qualified "
        "healthcare professional for medical advice, diagnosis, or treatment."
    )
