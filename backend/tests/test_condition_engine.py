"""Tests for the Condition Matching Engine."""

import pytest
from app.engines.condition_engine import ConditionEngine
from app.schemas.patient import PatientProfile, SymptomEntry, AgeBracket, SexAtBirth
from app.schemas.session import FollowUpAnswer
from app.schemas.assessment import ConditionLikelihood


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


def make_symptom(code: str) -> SymptomEntry:
    return SymptomEntry(symptom_code=code)


@pytest.fixture
def engine():
    return ConditionEngine()


class TestConditionEngine:
    def test_loads_conditions(self, engine):
        assert len(engine._conditions) > 10

    def test_cold_symptoms_match_common_cold(self, engine):
        symptoms = [make_symptom("runny_nose"), make_symptom("sneezing")]
        patient = make_patient()
        results = engine.assess(symptoms, patient, [], ["upper_respiratory"])
        ids = [c.condition_id for c in results]
        assert "common_cold" in ids

    def test_headache_matches_tension_headache(self, engine):
        symptoms = [make_symptom("headache")]
        patient = make_patient()
        answers = [
            FollowUpAnswer(question_id="headache_sudden_onset", answer_value="No"),
            FollowUpAnswer(question_id="headache_worst_ever", answer_value="No"),
            FollowUpAnswer(question_id="headache_location", answer_value="Both sides / all over"),
        ]
        results = engine.assess(symptoms, patient, answers, ["headache"])
        ids = [c.condition_id for c in results]
        assert "tension_headache" in ids

    def test_exclusion_answers_remove_condition(self, engine):
        symptoms = [make_symptom("headache")]
        patient = make_patient()
        answers = [
            FollowUpAnswer(question_id="headache_sudden_onset", answer_value="Yes"),
            FollowUpAnswer(question_id="neuro_weakness_one_side", answer_value="Yes"),
        ]
        results = engine.assess(symptoms, patient, answers, ["headache"])
        ids = [c.condition_id for c in results]
        assert "tension_headache" not in ids

    def test_gi_symptoms_match_gastroenteritis(self, engine):
        symptoms = [make_symptom("nausea"), make_symptom("vomiting"), make_symptom("diarrhea")]
        patient = make_patient()
        results = engine.assess(symptoms, patient, [], ["gi"])
        ids = [c.condition_id for c in results]
        assert "viral_gastroenteritis" in ids

    def test_sore_throat_with_fever_matches_possible_strep(self, engine):
        symptoms = [make_symptom("sore_throat"), make_symptom("fever")]
        patient = make_patient()
        answers = [
            FollowUpAnswer(question_id="throat_fever", answer_value="Yes"),
            FollowUpAnswer(question_id="throat_swollen_glands", answer_value="Yes"),
        ]
        results = engine.assess(symptoms, patient, answers, ["sore_throat"])
        ids = [c.condition_id for c in results]
        assert "possible_strep_throat" in ids

    def test_wrong_domain_returns_empty(self, engine):
        symptoms = [make_symptom("headache")]
        patient = make_patient()
        results = engine.assess(symptoms, patient, [], ["gi"])
        assert len(results) == 0

    def test_results_ranked_by_score(self, engine):
        symptoms = [make_symptom("runny_nose"), make_symptom("sneezing"), make_symptom("headache")]
        patient = make_patient()
        results = engine.assess(symptoms, patient, [], ["upper_respiratory"])
        if len(results) >= 2:
            assert results[0].likelihood.value in ("high", "moderate")

    def test_urinary_symptoms_match_uti(self, engine):
        symptoms = [make_symptom("urinary_burning"), make_symptom("urinary_frequency")]
        patient = make_patient()
        answers = [FollowUpAnswer(question_id="urinary_pain_burning", answer_value="Yes")]
        results = engine.assess(symptoms, patient, answers, ["urinary"])
        ids = [c.condition_id for c in results]
        assert "uncomplicated_uti" in ids

    def test_rash_with_new_product_matches_contact_dermatitis(self, engine):
        symptoms = [make_symptom("rash"), make_symptom("itching")]
        patient = make_patient()
        answers = [
            FollowUpAnswer(question_id="skin_itchy", answer_value="Yes"),
            FollowUpAnswer(question_id="skin_new_product", answer_value="Yes"),
        ]
        results = engine.assess(symptoms, patient, answers, ["skin"])
        ids = [c.condition_id for c in results]
        assert "contact_dermatitis" in ids
