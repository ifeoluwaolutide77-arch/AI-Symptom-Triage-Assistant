from __future__ import annotations

from enum import Enum
from pydantic import BaseModel, Field


class OTCCategory(str, Enum):
    ANALGESIC_ANTIPYRETIC = "analgesic_antipyretic"
    ORAL_REHYDRATION = "oral_rehydration"
    NASAL_SALINE = "nasal_saline"
    COUGH_SUPPRESSANT = "cough_suppressant"
    EXPECTORANT = "expectorant"
    DECONGESTANT = "decongestant"
    THROAT_SOOTHING = "throat_soothing"
    ANTACID = "antacid"
    ANTI_DIARRHEAL = "anti_diarrheal"
    ANTIHISTAMINE = "antihistamine"
    TOPICAL_SKIN = "topical_skin"
    EYE_COMFORT = "eye_comfort"
    MENSTRUAL_PAIN = "menstrual_pain"
    CONSTIPATION_SUPPORT = "constipation_support"
    SUPPORTIVE_NON_DRUG = "supportive_non_drug"


class OTCRecommendation(BaseModel):
    """A single gated OTC / supportive-care recommendation."""

    id: str
    symptom_target: str
    medication_category: OTCCategory
    category_label: str
    examples: list[str]
    purpose: str
    major_cautions: list[str] = Field(default_factory=list)
    contraindicated_for: list[str] = Field(
        default_factory=list,
        description="Population/context exclusions, e.g. 'pregnant', 'infant', 'aspirin_allergy'",
    )
    age_restriction: str | None = None
    pregnancy_safe: bool = False
    breastfeeding_safe: bool = False
    seek_care_triggers: list[str] = Field(default_factory=list)
    label_note: str = "Always read and follow the product label. Ask a pharmacist if unsure."
    non_drug_advice: list[str] = Field(default_factory=list)


class OTCGatingResult(BaseModel):
    """Explains why a recommendation was included or excluded."""

    recommendation_id: str
    included: bool
    exclusion_reason: str | None = None
