"""
Triage Disposition Engine.

Determines the final disposition level for the session based on:
  1. Red flag results (highest priority)
  2. Condition assessment results
  3. Patient vulnerability factors
  4. Domain escalation rules

The disposition can never be LESS severe than the highest
red-flag severity — this is enforced as an invariant.
"""

from __future__ import annotations

from app.schemas.assessment import (
    DispositionLevel,
    PossibleCondition,
    RedFlagResult,
    TriageDisposition,
)
from app.schemas.patient import PatientProfile

SEVERITY_RANK: dict[DispositionLevel, int] = {
    DispositionLevel.EMERGENCY_NOW: 0,
    DispositionLevel.URGENT_SAME_DAY: 1,
    DispositionLevel.CLINICIAN_REVIEW_SOON: 2,
    DispositionLevel.PHARMACIST_GUIDED_SELF_CARE: 3,
    DispositionLevel.SELF_CARE_WITH_WATCHFUL_WAITING: 4,
}

DISPOSITION_HEADLINES: dict[DispositionLevel, str] = {
    DispositionLevel.EMERGENCY_NOW: (
        "Seek Emergency Care Immediately"
    ),
    DispositionLevel.URGENT_SAME_DAY: (
        "See a Doctor or Urgent Care Today"
    ),
    DispositionLevel.CLINICIAN_REVIEW_SOON: (
        "Arrange a Clinician Appointment Soon"
    ),
    DispositionLevel.PHARMACIST_GUIDED_SELF_CARE: (
        "Pharmacist-Guided Self-Care May Be Appropriate"
    ),
    DispositionLevel.SELF_CARE_WITH_WATCHFUL_WAITING: (
        "Self-Care with Watchful Waiting"
    ),
}

DISPOSITION_EXPLANATIONS: dict[DispositionLevel, str] = {
    DispositionLevel.EMERGENCY_NOW: (
        "Based on your symptoms, this situation may require immediate emergency "
        "medical attention. Please do not delay seeking care."
    ),
    DispositionLevel.URGENT_SAME_DAY: (
        "Your symptoms suggest you should be seen by a doctor or healthcare "
        "professional today. If your condition worsens, seek emergency care."
    ),
    DispositionLevel.CLINICIAN_REVIEW_SOON: (
        "Your symptoms may benefit from a clinician review in the next few days. "
        "If anything changes or worsens, seek care sooner."
    ),
    DispositionLevel.PHARMACIST_GUIDED_SELF_CARE: (
        "Based on your reported symptoms, self-care measures and over-the-counter "
        "options may be appropriate. A pharmacist can help guide your choices."
    ),
    DispositionLevel.SELF_CARE_WITH_WATCHFUL_WAITING: (
        "Your symptoms appear consistent with a minor, self-limiting condition. "
        "Self-care measures may be sufficient, but monitor for any changes."
    ),
}

DEFAULT_SAFETY_NET: list[str] = [
    "Return for reassessment if symptoms worsen or do not improve.",
    "Seek emergency care immediately if you develop difficulty breathing, "
    "chest pain, sudden severe pain, confusion, or any new concerning symptoms.",
    "This assessment does not replace professional medical advice.",
]


class DispositionEngine:
    def determine(
        self,
        red_flags: list[RedFlagResult],
        conditions: list[PossibleCondition],
        patient: PatientProfile,
        escalation_domains: list[str] | None = None,
    ) -> TriageDisposition:
        floor = DispositionLevel.SELF_CARE_WITH_WATCHFUL_WAITING

        # Red flags set the floor
        if red_flags:
            rf_sev = red_flags[0].severity
            if SEVERITY_RANK[rf_sev] < SEVERITY_RANK[floor]:
                floor = rf_sev

        # Escalation-only domains force at least urgent
        if escalation_domains:
            esc_level = DispositionLevel.EMERGENCY_NOW
            if SEVERITY_RANK[esc_level] < SEVERITY_RANK[floor]:
                floor = esc_level

        # Serious conditions bump to clinician review
        if any(c.is_serious for c in conditions):
            candidate = DispositionLevel.CLINICIAN_REVIEW_SOON
            if SEVERITY_RANK[candidate] < SEVERITY_RANK[floor]:
                floor = candidate

        # Vulnerability uplift
        floor = self._apply_vulnerability_uplift(floor, patient)

        safety_net = list(DEFAULT_SAFETY_NET)
        if patient.is_pregnant:
            safety_net.insert(
                0,
                "During pregnancy, report any new or worsening symptoms to your "
                "midwife or obstetric team promptly.",
            )
        if patient.is_immunocompromised:
            safety_net.insert(
                0,
                "As an immunocompromised individual, monitor closely for any "
                "signs of infection and contact your healthcare team early.",
            )

        return TriageDisposition(
            level=floor,
            headline=DISPOSITION_HEADLINES[floor],
            explanation=DISPOSITION_EXPLANATIONS[floor],
            safety_net_advice=safety_net,
            red_flags_found=red_flags,
        )

    @staticmethod
    def _apply_vulnerability_uplift(
        current: DispositionLevel, patient: PatientProfile
    ) -> DispositionLevel:
        """
        For vulnerable populations currently at self-care level,
        uplift to pharmacist-guided at minimum.
        """
        if SEVERITY_RANK[current] <= SEVERITY_RANK[
            DispositionLevel.PHARMACIST_GUIDED_SELF_CARE
        ]:
            return current

        is_vulnerable = (
            patient.age_bracket.value in ("infant_0_1", "toddler_1_3", "elderly_65_plus")
            or patient.is_pregnant
            or patient.is_immunocompromised
            or len(patient.chronic_conditions) >= 2
            or len(patient.current_medications) >= 3
            or len(patient.failed_otc_treatment) > 0
        )
        if is_vulnerable:
            return DispositionLevel.PHARMACIST_GUIDED_SELF_CARE

        return current
