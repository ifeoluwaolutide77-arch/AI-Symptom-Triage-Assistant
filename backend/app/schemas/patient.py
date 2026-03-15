from __future__ import annotations

from enum import Enum
from pydantic import BaseModel, Field


class AgeBracket(str, Enum):
    INFANT = "infant_0_1"
    TODDLER = "toddler_1_3"
    CHILD = "child_4_11"
    ADOLESCENT = "adolescent_12_17"
    ADULT_YOUNG = "adult_18_39"
    ADULT_MIDDLE = "adult_40_64"
    ELDERLY = "elderly_65_plus"


class SexAtBirth(str, Enum):
    MALE = "male"
    FEMALE = "female"
    INTERSEX = "intersex"
    PREFER_NOT_TO_SAY = "prefer_not_to_say"


class SymptomEntry(BaseModel):
    """A single symptom reported by the patient."""

    symptom_code: str = Field(
        ..., description="Normalised identifier, e.g. 'headache', 'chest_pain'"
    )
    description: str = Field(
        "", description="Free-text description provided by the patient"
    )
    duration_hours: float | None = Field(
        None, description="How long the symptom has been present, in hours"
    )
    severity: int | None = Field(
        None, ge=1, le=10, description="Self-reported severity 1-10"
    )
    onset: str | None = Field(
        None, description="sudden / gradual / unknown"
    )
    frequency: str | None = Field(
        None, description="constant / intermittent / episodic"
    )
    progression: str | None = Field(
        None, description="improving / stable / worsening"
    )
    body_location: str | None = Field(
        None, description="Anatomical location if relevant"
    )


class PatientProfile(BaseModel):
    """Demographic and clinical context for the patient."""

    age_bracket: AgeBracket
    age_years: int | None = Field(None, ge=0, le=120)
    sex_at_birth: SexAtBirth = SexAtBirth.PREFER_NOT_TO_SAY
    is_pregnant: bool | None = None
    is_breastfeeding: bool | None = None
    known_allergies: list[str] = Field(default_factory=list)
    chronic_conditions: list[str] = Field(default_factory=list)
    current_medications: list[str] = Field(default_factory=list)
    temperature_celsius: float | None = Field(None, ge=30.0, le=45.0)
    pain_score: int | None = Field(None, ge=0, le=10)
    is_immunocompromised: bool = False
    recent_travel: bool | None = None
    failed_otc_treatment: list[str] = Field(
        default_factory=list,
        description="OTC treatments already tried without improvement",
    )
