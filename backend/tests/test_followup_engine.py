"""Tests for the Follow-Up Question Engine."""

import pytest
from app.engines.followup_engine import FollowUpEngine
from app.schemas.patient import SymptomEntry
from app.schemas.session import FollowUpAnswer


def make_symptom(code: str) -> SymptomEntry:
    return SymptomEntry(symptom_code=code)


@pytest.fixture
def engine():
    return FollowUpEngine()


class TestFollowUpEngine:
    def test_loads_domains(self, engine):
        assert len(engine.domain_keys) >= 12

    def test_identify_headache_domain(self, engine):
        symptoms = [make_symptom("headache")]
        domains = engine.identify_domains(symptoms)
        assert "headache" in domains

    def test_identify_gi_domain(self, engine):
        symptoms = [make_symptom("nausea"), make_symptom("vomiting")]
        domains = engine.identify_domains(symptoms)
        assert "gi" in domains

    def test_identify_multiple_domains(self, engine):
        symptoms = [make_symptom("headache"), make_symptom("rash")]
        domains = engine.identify_domains(symptoms)
        assert "headache" in domains
        assert "skin" in domains

    def test_get_questions_returns_questions(self, engine):
        questions = engine.get_questions(["headache"], [])
        assert len(questions) > 0

    def test_get_questions_skips_answered(self, engine):
        all_qs = engine.get_questions(["headache"], [])
        first_id = all_qs[0].question_id
        answered = [FollowUpAnswer(question_id=first_id, answer_value="test")]
        remaining = engine.get_questions(["headache"], answered)
        remaining_ids = [q.question_id for q in remaining]
        assert first_id not in remaining_ids

    def test_chest_is_escalation_domain(self, engine):
        assert engine.is_escalation_only_domain("chest")

    def test_headache_is_not_escalation_domain(self, engine):
        assert not engine.is_escalation_only_domain("headache")

    def test_get_domain_label(self, engine):
        label = engine.get_domain_label("headache")
        assert "Headache" in label

    def test_unknown_domain_returns_empty(self, engine):
        questions = engine.get_questions(["nonexistent_domain"], [])
        assert len(questions) == 0

    def test_safety_critical_questions_present_in_headache(self, engine):
        questions = engine.get_questions(["headache"], [])
        safety_qs = [q for q in questions if q.is_safety_critical]
        assert len(safety_qs) > 0

    def test_question_types_valid(self, engine):
        questions = engine.get_questions(["gi"], [])
        valid_types = {"single_choice", "multi_choice", "yes_no", "numeric", "free_text"}
        for q in questions:
            assert q.question_type.value in valid_types

    def test_no_duplicate_questions_across_domains(self, engine):
        questions = engine.get_questions(["headache", "fever"], [])
        ids = [q.question_id for q in questions]
        assert len(ids) == len(set(ids))
