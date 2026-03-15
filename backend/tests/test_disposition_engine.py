"""Tests for the Disposition Engine."""

import pytest
from app.engines.disposition_engine import DispositionEngine
from app.schemas.patient import PatientProfile, AgeBracket, SexAtBirth
from app.schemas.assessment import (
    DispositionLevel,
    RedFlagResult,
    PossibleCondition,
    ConditionLikelihood,
)


def make_patient(**overrides) -> PatientProfile:
    defaults = dict(
        age_bracket=AgeBracket.ADULT_YOUNG,
        sex_at_birth=SexAtBirth.PREFER_NOT_TO_SAY,
        known_allergies=[],
        chronic_conditions=[],
        current_medications=[],
        is_immunocompromised=False,
        failed_otc_treatment=[],
    )
    defaults.update(overrides)
    return PatientProfile(**defaults)


def make_red_flag(severity: DispositionLevel) -> RedFlagResult:
    return RedFlagResult(
        rule_id="TEST",
        rule_name="Test",
        severity=severity,
        user_message="Test",
        clinical_rationale="Test",
        recommended_action="Test",
        matched_symptoms=["test"],
    )


def make_condition(serious: bool = False) -> PossibleCondition:
    return PossibleCondition(
        condition_id="test",
        name="Test Condition",
        likelihood=ConditionLikelihood.MODERATE,
        reasoning="Test reasoning",
        is_serious=serious,
    )


@pytest.fixture
def engine():
    return DispositionEngine()


class TestDispositionEngine:
    def test_no_flags_default_self_care(self, engine):
        patient = make_patient()
        result = engine.determine([], [], patient)
        assert result.level == DispositionLevel.SELF_CARE_WITH_WATCHFUL_WAITING

    def test_emergency_flag_sets_emergency(self, engine):
        patient = make_patient()
        rf = [make_red_flag(DispositionLevel.EMERGENCY_NOW)]
        result = engine.determine(rf, [], patient)
        assert result.level == DispositionLevel.EMERGENCY_NOW

    def test_urgent_flag_sets_urgent(self, engine):
        patient = make_patient()
        rf = [make_red_flag(DispositionLevel.URGENT_SAME_DAY)]
        result = engine.determine(rf, [], patient)
        assert result.level == DispositionLevel.URGENT_SAME_DAY

    def test_serious_condition_bumps_to_clinician(self, engine):
        patient = make_patient()
        conds = [make_condition(serious=True)]
        result = engine.determine([], conds, patient)
        assert result.level in (
            DispositionLevel.CLINICIAN_REVIEW_SOON,
            DispositionLevel.PHARMACIST_GUIDED_SELF_CARE,
        )

    def test_escalation_domain_forces_emergency(self, engine):
        patient = make_patient()
        result = engine.determine([], [], patient, escalation_domains=["chest"])
        assert result.level == DispositionLevel.EMERGENCY_NOW

    def test_vulnerability_uplift_for_infant(self, engine):
        patient = make_patient(age_bracket=AgeBracket.INFANT)
        result = engine.determine([], [], patient)
        assert result.level == DispositionLevel.PHARMACIST_GUIDED_SELF_CARE

    def test_vulnerability_uplift_for_elderly(self, engine):
        patient = make_patient(age_bracket=AgeBracket.ELDERLY)
        result = engine.determine([], [], patient)
        assert result.level == DispositionLevel.PHARMACIST_GUIDED_SELF_CARE

    def test_vulnerability_uplift_for_pregnant(self, engine):
        patient = make_patient(
            sex_at_birth=SexAtBirth.FEMALE, is_pregnant=True
        )
        result = engine.determine([], [], patient)
        assert result.level == DispositionLevel.PHARMACIST_GUIDED_SELF_CARE

    def test_vulnerability_uplift_for_immunocompromised(self, engine):
        patient = make_patient(is_immunocompromised=True)
        result = engine.determine([], [], patient)
        assert result.level == DispositionLevel.PHARMACIST_GUIDED_SELF_CARE

    def test_vulnerability_uplift_for_failed_otc(self, engine):
        patient = make_patient(failed_otc_treatment=["paracetamol"])
        result = engine.determine([], [], patient)
        assert result.level == DispositionLevel.PHARMACIST_GUIDED_SELF_CARE

    def test_safety_net_advice_always_present(self, engine):
        patient = make_patient()
        result = engine.determine([], [], patient)
        assert len(result.safety_net_advice) > 0

    def test_pregnancy_safety_net_added(self, engine):
        patient = make_patient(
            sex_at_birth=SexAtBirth.FEMALE, is_pregnant=True
        )
        result = engine.determine([], [], patient)
        assert any("pregnancy" in a.lower() for a in result.safety_net_advice)

    def test_cannot_downgrade_from_emergency(self, engine):
        patient = make_patient()
        rf = [make_red_flag(DispositionLevel.EMERGENCY_NOW)]
        conds = [make_condition(serious=False)]
        result = engine.determine(rf, conds, patient)
        assert result.level == DispositionLevel.EMERGENCY_NOW
