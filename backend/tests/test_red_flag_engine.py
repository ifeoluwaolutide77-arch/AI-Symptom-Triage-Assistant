"""Tests for the deterministic Red Flag Engine."""

import pytest
from app.engines.red_flag_engine import RedFlagEngine
from app.schemas.patient import PatientProfile, SymptomEntry, AgeBracket, SexAtBirth
from app.schemas.session import FollowUpAnswer
from app.schemas.assessment import DispositionLevel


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


def make_symptom(code: str, **kw) -> SymptomEntry:
    return SymptomEntry(symptom_code=code, **kw)


@pytest.fixture
def engine():
    return RedFlagEngine()


class TestRedFlagEngine:
    def test_loads_rules(self, engine):
        assert len(engine.rules) > 30, "Should load 30+ red flag rules"

    def test_chest_pain_triggers_emergency(self, engine):
        symptoms = [make_symptom("chest_pain")]
        patient = make_patient()
        results = engine.evaluate(symptoms, patient)
        assert len(results) > 0
        assert results[0].severity == DispositionLevel.EMERGENCY_NOW
        assert "RF-CHEST-001" in [r.rule_id for r in results]

    def test_shortness_of_breath_triggers_emergency(self, engine):
        symptoms = [make_symptom("shortness_of_breath")]
        patient = make_patient()
        results = engine.evaluate(symptoms, patient)
        assert any(r.severity == DispositionLevel.EMERGENCY_NOW for r in results)

    def test_confusion_triggers_emergency(self, engine):
        symptoms = [make_symptom("confusion")]
        patient = make_patient()
        results = engine.evaluate(symptoms, patient)
        assert any(r.rule_id == "RF-NEURO-001" for r in results)

    def test_seizure_triggers_emergency(self, engine):
        symptoms = [make_symptom("seizure")]
        patient = make_patient()
        results = engine.evaluate(symptoms, patient)
        assert any(r.severity == DispositionLevel.EMERGENCY_NOW for r in results)

    def test_anaphylaxis_signs_trigger_emergency(self, engine):
        symptoms = [make_symptom("swelling_face"), make_symptom("shortness_of_breath")]
        patient = make_patient()
        results = engine.evaluate(symptoms, patient)
        assert any(r.rule_id == "RF-ALLERGY-001" for r in results)

    def test_bloody_vomit_triggers_emergency(self, engine):
        symptoms = [make_symptom("bloody_vomit")]
        patient = make_patient()
        results = engine.evaluate(symptoms, patient)
        assert any(r.rule_id == "RF-GI-001" for r in results)
        assert results[0].severity == DispositionLevel.EMERGENCY_NOW

    def test_bloody_stool_triggers_urgent(self, engine):
        symptoms = [make_symptom("bloody_stool")]
        patient = make_patient()
        results = engine.evaluate(symptoms, patient)
        assert any(r.rule_id == "RF-GI-002" for r in results)

    def test_infant_fever_triggers_emergency(self, engine):
        symptoms = [make_symptom("fever")]
        patient = make_patient(age_bracket=AgeBracket.INFANT)
        results = engine.evaluate(symptoms, patient)
        assert any(r.rule_id == "RF-FEVER-002" for r in results)
        assert any(r.severity == DispositionLevel.EMERGENCY_NOW for r in results)

    def test_immunocompromised_fever_triggers_urgent(self, engine):
        symptoms = [make_symptom("fever")]
        patient = make_patient(is_immunocompromised=True)
        results = engine.evaluate(symptoms, patient)
        assert any(r.rule_id == "RF-FEVER-003" for r in results)

    def test_pregnant_abdominal_pain_triggers_emergency(self, engine):
        symptoms = [make_symptom("abdominal_pain")]
        patient = make_patient(
            sex_at_birth=SexAtBirth.FEMALE, is_pregnant=True
        )
        results = engine.evaluate(symptoms, patient)
        assert any(r.rule_id == "RF-PREG-001" for r in results)

    def test_pregnant_vaginal_bleeding_triggers_emergency(self, engine):
        symptoms = [make_symptom("vaginal_bleeding_unexpected")]
        patient = make_patient(
            sex_at_birth=SexAtBirth.FEMALE, is_pregnant=True
        )
        results = engine.evaluate(symptoms, patient)
        assert any(r.rule_id == "RF-PREG-002" for r in results)

    def test_back_pain_with_neuro_answers_triggers_emergency(self, engine):
        symptoms = [make_symptom("back_pain")]
        patient = make_patient()
        answers = [FollowUpAnswer(question_id="msk_leg_weakness", answer_value="Yes")]
        results = engine.evaluate(symptoms, patient, answers)
        assert any(r.rule_id == "RF-MSK-001" for r in results)

    def test_headache_thunderclap_triggers_emergency(self, engine):
        symptoms = [make_symptom("headache")]
        patient = make_patient()
        answers = [
            FollowUpAnswer(question_id="headache_worst_ever", answer_value="Yes"),
        ]
        results = engine.evaluate(symptoms, patient, answers)
        assert any(r.rule_id == "RF-HEADACHE-001" for r in results)

    def test_meningism_triad_triggers_emergency(self, engine):
        symptoms = [
            make_symptom("neck_stiffness"),
            make_symptom("fever"),
            make_symptom("headache"),
        ]
        patient = make_patient()
        results = engine.evaluate(symptoms, patient)
        assert any(r.rule_id == "RF-MENING-001" for r in results)

    def test_mild_symptoms_no_red_flags(self, engine):
        symptoms = [make_symptom("runny_nose"), make_symptom("sneezing")]
        patient = make_patient()
        results = engine.evaluate(symptoms, patient)
        assert len(results) == 0, "Mild cold symptoms should not trigger red flags"

    def test_results_ordered_by_severity(self, engine):
        symptoms = [
            make_symptom("chest_pain"),
            make_symptom("bloody_stool"),
        ]
        patient = make_patient()
        results = engine.evaluate(symptoms, patient)
        assert len(results) >= 2
        severity_order = [r.severity for r in results]
        assert severity_order[0] == DispositionLevel.EMERGENCY_NOW

    def test_highest_severity_helper(self, engine):
        symptoms = [make_symptom("chest_pain")]
        patient = make_patient()
        results = engine.evaluate(symptoms, patient)
        highest = engine.get_highest_severity(results)
        assert highest == DispositionLevel.EMERGENCY_NOW

    def test_no_results_returns_none_severity(self, engine):
        assert engine.get_highest_severity([]) is None

    def test_severe_abdominal_pain_triggers_emergency(self, engine):
        symptoms = [make_symptom("abdominal_pain", severity=9)]
        patient = make_patient()
        results = engine.evaluate(symptoms, patient)
        assert any(r.rule_id == "RF-GI-003" for r in results)

    def test_suicidal_ideation_from_answers(self, engine):
        symptoms = [make_symptom("headache")]
        patient = make_patient()
        answers = [
            FollowUpAnswer(question_id="mental_suicidal", answer_value="yes"),
        ]
        results = engine.evaluate(symptoms, patient, answers)
        assert any(r.rule_id == "RF-MENTAL-001" for r in results)

    def test_elderly_confusion_triggers_urgent(self, engine):
        symptoms = [make_symptom("confusion")]
        patient = make_patient(age_bracket=AgeBracket.ELDERLY)
        results = engine.evaluate(symptoms, patient)
        emergency_ids = {r.rule_id for r in results if r.severity == DispositionLevel.EMERGENCY_NOW}
        assert "RF-NEURO-001" in emergency_ids

    def test_cough_with_blood_answer_triggers_urgent(self, engine):
        symptoms = [make_symptom("cough")]
        patient = make_patient()
        answers = [FollowUpAnswer(question_id="cough_blood", answer_value="Yes")]
        results = engine.evaluate(symptoms, patient, answers)
        assert any(r.rule_id == "RF-COUGH-001" for r in results)

    def test_eye_sudden_vision_loss_triggers_emergency(self, engine):
        symptoms = [make_symptom("eye_redness")]
        patient = make_patient()
        answers = [FollowUpAnswer(question_id="eye_sudden_vision_loss", answer_value="Yes")]
        results = engine.evaluate(symptoms, patient, answers)
        assert any(r.rule_id == "RF-EYE-001" for r in results)
