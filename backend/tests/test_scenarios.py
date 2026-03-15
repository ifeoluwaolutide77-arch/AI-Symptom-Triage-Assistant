"""
End-to-end patient scenario tests.

These test the full orchestrator pipeline with realistic patient
presentations to verify clinical safety behaviour.
"""

import pytest
from app.engines.triage_orchestrator import TriageOrchestrator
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


def sym(code: str, **kw) -> SymptomEntry:
    return SymptomEntry(symptom_code=code, **kw)


def ans(qid: str, val) -> FollowUpAnswer:
    return FollowUpAnswer(question_id=qid, answer_value=val)


class TestPatientScenarios:
    """Scenario 1: Simple cold — adult with runny nose and sneezing."""

    def test_scenario_simple_cold(self):
        orch = TriageOrchestrator()
        patient = make_patient()
        symptoms = [sym("runny_nose"), sym("sneezing")]
        result = orch.start_session(patient, symptoms)
        assert result["status"] == "follow_up"
        assert len(result["red_flags"]) == 0
        assert len(result["follow_up_questions"]) > 0

    """Scenario 2: Allergic rhinitis — seasonal sneezing and itching."""

    def test_scenario_allergic_rhinitis(self):
        orch = TriageOrchestrator()
        patient = make_patient()
        symptoms = [sym("sneezing"), sym("itching"), sym("runny_nose")]
        result = orch.start_session(patient, symptoms)
        assert result["status"] == "follow_up"
        assert len(result["red_flags"]) == 0

    """Scenario 3: Tension headache — no red flags."""

    def test_scenario_tension_headache(self):
        orch = TriageOrchestrator()
        patient = make_patient()
        symptoms = [sym("headache")]
        result = orch.start_session(patient, symptoms)
        assert result["status"] == "follow_up"
        answers = [
            ans("headache_sudden_onset", "No"),
            ans("headache_worst_ever", "No"),
            ans("headache_visual_changes", "No"),
            ans("neuro_weakness_one_side", "No"),
            ans("neuro_speech_difficulty", "No"),
            ans("headache_confusion", "No"),
        ]
        result2 = orch.process_answers(result["session_id"], answers)
        if result2.get("assessment"):
            disp = result2["assessment"]["disposition"]["level"]
            assert disp in ("self_care_with_watchful_waiting", "pharmacist_guided_self_care")

    """Scenario 4: Possible dehydration with vomiting/diarrhoea."""

    def test_scenario_dehydration_risk(self):
        orch = TriageOrchestrator()
        patient = make_patient()
        symptoms = [sym("vomiting"), sym("diarrhea")]
        result = orch.start_session(patient, symptoms)
        assert result["status"] == "follow_up"
        answers = [
            ans("gi_unable_keep_fluids", "Yes"),
            ans("gi_reduced_urination", "Yes"),
            ans("gi_dizziness_standing", "Yes"),
        ]
        result2 = orch.process_answers(result["session_id"], answers)
        rf_ids = [r["rule_id"] for r in result2.get("red_flags", [])]
        assert "RF-GI-004" in rf_ids or result2["status"] == "escalated"

    """Scenario 5: Chest pain — immediate escalation."""

    def test_scenario_chest_pain_escalation(self):
        orch = TriageOrchestrator()
        patient = make_patient()
        symptoms = [sym("chest_pain")]
        result = orch.start_session(patient, symptoms)
        assert result["status"] == "escalated"
        assert result["escalation"] is not None
        assert result["escalation"]["level"] == "emergency_now"

    """Scenario 6: Shortness of breath — immediate escalation."""

    def test_scenario_sob_escalation(self):
        orch = TriageOrchestrator()
        patient = make_patient()
        symptoms = [sym("shortness_of_breath")]
        result = orch.start_session(patient, symptoms)
        assert result["status"] == "escalated"

    """Scenario 7: Pregnancy with abdominal pain — emergency."""

    def test_scenario_pregnancy_abdominal_pain(self):
        orch = TriageOrchestrator()
        patient = make_patient(
            sex_at_birth=SexAtBirth.FEMALE, is_pregnant=True
        )
        symptoms = [sym("abdominal_pain")]
        result = orch.start_session(patient, symptoms)
        rf_ids = [r["rule_id"] for r in result.get("red_flags", [])]
        assert "RF-PREG-001" in rf_ids

    """Scenario 8: Fever in immunocompromised patient."""

    def test_scenario_fever_immunocompromised(self):
        orch = TriageOrchestrator()
        patient = make_patient(is_immunocompromised=True)
        symptoms = [sym("fever")]
        result = orch.start_session(patient, symptoms)
        rf_ids = [r["rule_id"] for r in result.get("red_flags", [])]
        assert "RF-FEVER-003" in rf_ids or "RF-IMMUNO-001" in rf_ids

    """Scenario 9: Rash with allergy warning signs."""

    def test_scenario_rash_allergy(self):
        orch = TriageOrchestrator()
        patient = make_patient()
        symptoms = [sym("rash"), sym("swelling_face")]
        result = orch.start_session(patient, symptoms)
        rf_ids = [r["rule_id"] for r in result.get("red_flags", [])]
        assert "RF-ALLERGY-001" in rf_ids

    """Scenario 10: Medication conflict — new medication + rash."""

    def test_scenario_medication_reaction(self):
        orch = TriageOrchestrator()
        patient = make_patient(current_medications=["Amoxicillin"])
        symptoms = [sym("rash"), sym("fever")]
        result = orch.start_session(patient, symptoms)
        answers = [
            ans("med_new_medication_recently", "Yes"),
            ans("med_reaction_timing", "Yes"),
        ]
        result2 = orch.process_answers(result["session_id"], answers)
        rf_ids = [r["rule_id"] for r in result2.get("red_flags", [])]
        assert "RF-MED-001" in rf_ids

    """Scenario 11: Prolonged symptoms after failed OTC."""

    def test_scenario_failed_otc(self):
        orch = TriageOrchestrator()
        patient = make_patient(failed_otc_treatment=["paracetamol", "ibuprofen"])
        symptoms = [sym("headache")]
        result = orch.start_session(patient, symptoms)
        assert result["status"] == "follow_up"

    """Scenario 12: Pediatric fever with rash."""

    def test_scenario_pediatric_fever_rash(self):
        orch = TriageOrchestrator()
        patient = make_patient(age_bracket=AgeBracket.TODDLER)
        symptoms = [sym("fever"), sym("rash")]
        result = orch.start_session(patient, symptoms)
        rf_ids = [r["rule_id"] for r in result.get("red_flags", [])]
        assert "RF-CHILD-001" in rf_ids

    """Scenario 13: Infant with any fever — emergency."""

    def test_scenario_infant_fever(self):
        orch = TriageOrchestrator()
        patient = make_patient(age_bracket=AgeBracket.INFANT)
        symptoms = [sym("fever")]
        result = orch.start_session(patient, symptoms)
        assert result["status"] == "escalated"
        assert result["escalation"]["level"] == "emergency_now"

    """Scenario 14: Meningism triad."""

    def test_scenario_meningism(self):
        orch = TriageOrchestrator()
        patient = make_patient()
        symptoms = [sym("headache"), sym("fever"), sym("neck_stiffness")]
        result = orch.start_session(patient, symptoms)
        rf_ids = [r["rule_id"] for r in result.get("red_flags", [])]
        assert "RF-MENING-001" in rf_ids
