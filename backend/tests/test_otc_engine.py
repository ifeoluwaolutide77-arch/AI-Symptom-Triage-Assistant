"""Tests for the Gated OTC Recommendation Engine."""

import pytest
from app.engines.otc_engine import OTCEngine
from app.schemas.patient import PatientProfile, AgeBracket, SexAtBirth
from app.schemas.assessment import DispositionLevel, RedFlagResult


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
        rule_id="TEST-RF",
        rule_name="Test flag",
        severity=severity,
        user_message="Test",
        clinical_rationale="Test",
        recommended_action="Test",
        matched_symptoms=["test"],
    )


@pytest.fixture
def engine():
    return OTCEngine()


class TestOTCEngine:
    def test_loads_recommendations(self, engine):
        assert len(engine._recommendations) > 10

    def test_headache_gets_analgesic(self, engine):
        patient = make_patient()
        results = engine.recommend(["headache"], patient, [])
        ids = [r.id for r in results]
        assert "OTC-ANALGESIC-001" in ids

    def test_runny_nose_gets_nasal_saline(self, engine):
        patient = make_patient()
        results = engine.recommend(["runny_nose"], patient, [])
        ids = [r.id for r in results]
        assert "OTC-NASAL-001" in ids

    def test_blocked_by_emergency_red_flag(self, engine):
        patient = make_patient()
        rf = [make_red_flag(DispositionLevel.EMERGENCY_NOW)]
        results = engine.recommend(["headache"], patient, rf)
        assert len(results) == 0

    def test_blocked_by_urgent_red_flag(self, engine):
        patient = make_patient()
        rf = [make_red_flag(DispositionLevel.URGENT_SAME_DAY)]
        results = engine.recommend(["headache"], patient, rf)
        assert len(results) == 0

    def test_not_blocked_by_clinician_review_flag(self, engine):
        patient = make_patient()
        rf = [make_red_flag(DispositionLevel.CLINICIAN_REVIEW_SOON)]
        results = engine.recommend(["headache"], patient, rf)
        assert len(results) > 0

    def test_pregnancy_excludes_unsafe(self, engine):
        patient = make_patient(
            sex_at_birth=SexAtBirth.FEMALE, is_pregnant=True
        )
        results = engine.recommend(["headache"], patient, [])
        for r in results:
            assert r.pregnancy_safe, f"{r.id} should not appear for pregnant patients"

    def test_breastfeeding_excludes_unsafe(self, engine):
        patient = make_patient(
            sex_at_birth=SexAtBirth.FEMALE, is_breastfeeding=True
        )
        results = engine.recommend(["headache"], patient, [])
        for r in results:
            assert r.breastfeeding_safe, f"{r.id} should not appear for breastfeeding"

    def test_diarrhea_gets_ors_and_antidiarrheal(self, engine):
        patient = make_patient()
        results = engine.recommend(["diarrhea"], patient, [])
        ids = [r.id for r in results]
        assert "OTC-ORS-001" in ids

    def test_allergy_symptoms_gets_antihistamine(self, engine):
        patient = make_patient()
        results = engine.recommend(["itching", "sneezing"], patient, [])
        ids = [r.id for r in results]
        assert "OTC-ANTIHIST-001" in ids

    def test_heartburn_gets_antacid(self, engine):
        patient = make_patient()
        results = engine.recommend(["heartburn"], patient, [])
        ids = [r.id for r in results]
        assert "OTC-ANTACID-001" in ids

    def test_no_symptoms_returns_empty(self, engine):
        patient = make_patient()
        results = engine.recommend([], patient, [])
        assert len(results) == 0

    def test_unknown_symptom_returns_empty(self, engine):
        patient = make_patient()
        results = engine.recommend(["xyzzy_unknown"], patient, [])
        assert len(results) == 0

    def test_sore_throat_gets_throat_and_analgesic(self, engine):
        patient = make_patient()
        results = engine.recommend(["sore_throat"], patient, [])
        ids = [r.id for r in results]
        assert "OTC-THROAT-001" in ids
        assert "OTC-ANALGESIC-001" in ids

    def test_menstrual_pain_gets_relief(self, engine):
        patient = make_patient(sex_at_birth=SexAtBirth.FEMALE)
        results = engine.recommend(["menstrual_pain"], patient, [])
        ids = [r.id for r in results]
        assert "OTC-MENSTRUAL-001" in ids

    def test_skin_gets_topical(self, engine):
        patient = make_patient()
        results = engine.recommend(["rash"], patient, [])
        ids = [r.id for r in results]
        assert "OTC-SKIN-001" in ids

    def test_all_recommendations_have_label_note(self, engine):
        patient = make_patient()
        for code in ["headache", "runny_nose", "diarrhea", "rash", "heartburn"]:
            results = engine.recommend([code], patient, [])
            for r in results:
                assert r.label_note, f"{r.id} missing label note"
