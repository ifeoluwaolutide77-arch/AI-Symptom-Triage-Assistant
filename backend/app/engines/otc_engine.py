"""
Gated OTC Recommendation Engine.

Produces OTC / supportive-care recommendations ONLY when:
  1. No emergency or urgent red flags are active.
  2. Patient context (age, pregnancy, allergies) is available.
  3. The symptom domain supports self-care.

Every recommendation is individually gated against the patient
profile to exclude contraindicated products.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from app.schemas.assessment import DispositionLevel, RedFlagResult
from app.schemas.otc import OTCCategory, OTCRecommendation
from app.schemas.patient import PatientProfile

logger = logging.getLogger(__name__)

BLOCKING_SEVERITIES = {
    DispositionLevel.EMERGENCY_NOW,
    DispositionLevel.URGENT_SAME_DAY,
}

SYMPTOM_TO_TARGET: dict[str, list[str]] = {
    "headache": ["pain_fever"],
    "fever": ["pain_fever"],
    "body_aches": ["pain_fever"],
    "sore_throat": ["pain_fever", "sore_throat"],
    "runny_nose": ["nasal_congestion"],
    "sneezing": ["allergy_symptoms", "nasal_congestion"],
    "cough": ["cough"],
    "nausea": ["dehydration_support"],
    "vomiting": ["dehydration_support"],
    "diarrhea": ["dehydration_support", "diarrhea"],
    "heartburn": ["heartburn_indigestion"],
    "constipation": ["constipation"],
    "rash": ["skin_irritation"],
    "itching": ["skin_irritation", "allergy_symptoms"],
    "eye_redness": ["eye_discomfort"],
    "eye_discharge": ["eye_discomfort"],
    "menstrual_pain": ["menstrual_pain"],
    "joint_pain": ["pain_fever"],
    "back_pain": ["pain_fever"],
    "ear_pain": ["pain_fever"],
    "allergic_reaction": ["allergy_symptoms"],
    "hives": ["allergy_symptoms"],
    "abdominal_pain": ["pain_fever"],
}


class OTCEngine:
    def __init__(self, otc_path: Path | None = None):
        if otc_path is None:
            otc_path = (
                Path(__file__).parent.parent / "rules" / "otc_recommendations.json"
            )
        self._recommendations: list[dict] = []
        self._load(otc_path)

    def _load(self, path: Path) -> None:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self._recommendations = data.get("recommendations", [])
        logger.info("Loaded %d OTC recommendation templates", len(self._recommendations))

    def recommend(
        self,
        symptom_codes: list[str],
        patient: PatientProfile,
        red_flag_results: list[RedFlagResult],
        escalation_domains: list[str] | None = None,
    ) -> list[OTCRecommendation]:
        """Return filtered, patient-safe OTC recommendations."""

        if self._has_blocking_red_flags(red_flag_results):
            logger.info("OTC recommendations blocked: high-severity red flags active")
            return []

        targets = set()
        for code in symptom_codes:
            targets.update(SYMPTOM_TO_TARGET.get(code, []))

        if not targets:
            return []

        results: list[OTCRecommendation] = []
        for rec in self._recommendations:
            if rec["symptom_target"] not in targets:
                continue
            if not self._is_safe_for_patient(rec, patient):
                continue
            results.append(
                OTCRecommendation(
                    id=rec["id"],
                    symptom_target=rec["symptom_target"],
                    medication_category=OTCCategory(rec["medication_category"]),
                    category_label=rec["category_label"],
                    examples=rec["examples"],
                    purpose=rec["purpose"],
                    major_cautions=rec.get("major_cautions", []),
                    contraindicated_for=rec.get("contraindicated_for", []),
                    age_restriction=rec.get("age_restriction"),
                    pregnancy_safe=rec.get("pregnancy_safe", False),
                    breastfeeding_safe=rec.get("breastfeeding_safe", False),
                    seek_care_triggers=rec.get("seek_care_triggers", []),
                    label_note=rec.get(
                        "label_note",
                        "Always follow the product label. Consult a pharmacist if unsure.",
                    ),
                    non_drug_advice=rec.get("non_drug_advice", []),
                )
            )

        return results

    @staticmethod
    def _has_blocking_red_flags(results: list[RedFlagResult]) -> bool:
        return any(r.severity in BLOCKING_SEVERITIES for r in results)

    def _is_safe_for_patient(self, rec: dict, patient: PatientProfile) -> bool:
        if patient.is_pregnant and not rec.get("pregnancy_safe", False):
            logger.debug("OTC %s excluded: not pregnancy-safe", rec["id"])
            return False

        if patient.is_breastfeeding and not rec.get("breastfeeding_safe", False):
            logger.debug("OTC %s excluded: not breastfeeding-safe", rec["id"])
            return False

        contraindicated = set(rec.get("contraindicated_for", []))
        patient_allergy_tags = {a.lower().replace(" ", "_") for a in patient.known_allergies}
        if contraindicated & patient_allergy_tags:
            logger.debug("OTC %s excluded: allergy contraindication", rec["id"])
            return False

        child_brackets = {"infant_0_1", "toddler_1_3", "child_4_11"}
        if patient.age_bracket.value in child_brackets:
            age_note = rec.get("age_restriction", "") or ""
            if "not recommended for children" in age_note.lower():
                return False
            if "not for young children" in age_note.lower():
                return False
            if "adults" in age_note.lower() and "children" not in age_note.lower():
                return False

        return True
