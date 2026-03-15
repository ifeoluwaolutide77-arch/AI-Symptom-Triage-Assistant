"""
Deterministic Red Flag Engine.

This engine evaluates patient symptoms and context against a set of
JSON-defined red-flag rules. It is fully deterministic — no AI/LLM
calls are made. All safety-critical escalation decisions originate here.

The engine's output CANNOT be overridden or downgraded by any
downstream component (AI summarization, OTC engine, etc.).
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from app.schemas.assessment import DispositionLevel, RedFlagResult, RedFlagRule
from app.schemas.patient import PatientProfile, SymptomEntry
from app.schemas.session import FollowUpAnswer

logger = logging.getLogger(__name__)

SEVERITY_RANK: dict[DispositionLevel, int] = {
    DispositionLevel.EMERGENCY_NOW: 0,
    DispositionLevel.URGENT_SAME_DAY: 1,
    DispositionLevel.CLINICIAN_REVIEW_SOON: 2,
    DispositionLevel.PHARMACIST_GUIDED_SELF_CARE: 3,
    DispositionLevel.SELF_CARE_WITH_WATCHFUL_WAITING: 4,
}


class RedFlagEngine:
    """Loads red-flag rules from JSON and evaluates them deterministically."""

    def __init__(self, rules_path: Path | None = None):
        if rules_path is None:
            rules_path = Path(__file__).parent.parent / "rules" / "red_flags.json"
        self._rules: list[RedFlagRule] = []
        self._load_rules(rules_path)

    def _load_rules(self, path: Path) -> None:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        for raw in data.get("rules", []):
            self._rules.append(RedFlagRule(**raw))
        logger.info("Loaded %d red-flag rules", len(self._rules))

    @property
    def rules(self) -> list[RedFlagRule]:
        return list(self._rules)

    def evaluate(
        self,
        symptoms: list[SymptomEntry],
        patient: PatientProfile,
        answers: list[FollowUpAnswer] | None = None,
    ) -> list[RedFlagResult]:
        """
        Evaluate all red-flag rules against current session state.
        Returns a list of triggered results, ordered by severity (most severe first).
        """
        symptom_codes = {s.symptom_code for s in symptoms}
        answer_map = self._build_answer_map(answers or [])
        results: list[RedFlagResult] = []

        for rule in self._rules:
            matched = self._check_rule(rule, symptom_codes, patient, answer_map, symptoms)
            if matched is not None:
                results.append(matched)

        results.sort(key=lambda r: SEVERITY_RANK.get(r.severity, 99))
        return results

    def get_highest_severity(
        self, results: list[RedFlagResult]
    ) -> DispositionLevel | None:
        if not results:
            return None
        return results[0].severity

    def _check_rule(
        self,
        rule: RedFlagRule,
        symptom_codes: set[str],
        patient: PatientProfile,
        answer_map: dict[str, Any],
        symptoms: list[SymptomEntry],
    ) -> RedFlagResult | None:
        matched_symptoms: list[str] = []
        matched_conditions: dict[str, Any] = {}

        # -- Check trigger_symptoms --
        if rule.trigger_symptoms:
            overlap = symptom_codes & set(rule.trigger_symptoms)
            if rule.required_all:
                if not overlap or len(overlap) < len(rule.trigger_symptoms):
                    return None
            else:
                if not overlap:
                    if not rule.trigger_conditions:
                        return None
                    if not self._conditions_only_match(
                        rule, patient, answer_map, symptoms
                    ):
                        return None
            matched_symptoms = list(overlap)

        # -- Check trigger_conditions --
        conds = rule.trigger_conditions
        if conds:
            cond_pass, cond_detail = self._evaluate_conditions(
                conds, patient, answer_map, symptoms
            )
            if not cond_pass:
                return None
            matched_conditions = cond_detail

        # -- Population-specific checks --
        if rule.population_specific:
            if not self._population_matches(rule.population_specific, patient):
                return None

        return RedFlagResult(
            rule_id=rule.id,
            rule_name=rule.name,
            severity=rule.severity,
            user_message=rule.user_message,
            clinical_rationale=rule.clinical_rationale,
            recommended_action=rule.recommended_action,
            matched_symptoms=matched_symptoms,
            matched_conditions=matched_conditions,
        )

    def _conditions_only_match(
        self,
        rule: RedFlagRule,
        patient: PatientProfile,
        answer_map: dict[str, Any],
        symptoms: list[SymptomEntry],
    ) -> bool:
        """For rules with empty trigger_symptoms but non-empty conditions."""
        ok, _ = self._evaluate_conditions(
            rule.trigger_conditions, patient, answer_map, symptoms
        )
        return ok

    def _evaluate_conditions(
        self,
        conds: dict,
        patient: PatientProfile,
        answer_map: dict[str, Any],
        symptoms: list[SymptomEntry],
    ) -> tuple[bool, dict]:
        detail: dict[str, Any] = {}

        if "is_pregnant" in conds:
            if patient.is_pregnant != conds["is_pregnant"]:
                return False, {}
            detail["is_pregnant"] = True

        if "is_immunocompromised" in conds:
            if patient.is_immunocompromised != conds["is_immunocompromised"]:
                return False, {}
            detail["is_immunocompromised"] = True

        if "age_bracket_in" in conds:
            if patient.age_bracket.value not in conds["age_bracket_in"]:
                return False, {}
            detail["age_bracket_match"] = patient.age_bracket.value

        if "age_bracket_not" in conds:
            if patient.age_bracket.value in conds["age_bracket_not"]:
                return False, {}

        if "temperature_gte" in conds:
            if patient.temperature_celsius is None:
                return False, {}
            if patient.temperature_celsius < conds["temperature_gte"]:
                return False, {}
            detail["temperature"] = patient.temperature_celsius

        if "severity_gte" in conds:
            max_sev = max(
                (s.severity for s in symptoms if s.severity is not None), default=0
            )
            if max_sev < conds["severity_gte"]:
                return False, {}
            detail["max_severity"] = max_sev

        if "symptom_count_gte" in conds:
            if len(symptoms) < conds["symptom_count_gte"]:
                return False, {}
            detail["symptom_count"] = len(symptoms)

        if "answer_contains" in conds:
            ac = conds["answer_contains"]
            q_ids = ac.get("question_ids", [])
            vals = set(ac.get("values", []))
            found_any = False
            for qid in q_ids:
                ans_val = answer_map.get(qid)
                if ans_val is not None:
                    if isinstance(ans_val, list):
                        if vals & set(ans_val):
                            found_any = True
                            detail[f"answer_{qid}"] = ans_val
                    elif str(ans_val).lower() in {v.lower() for v in vals}:
                        found_any = True
                        detail[f"answer_{qid}"] = ans_val
            if not found_any:
                return False, {}

        return True, detail

    @staticmethod
    def _population_matches(
        tags: list[str], patient: PatientProfile
    ) -> bool:
        for tag in tags:
            if tag == "pregnant" and patient.is_pregnant:
                return True
            if tag == "infant" and patient.age_bracket.value in (
                "infant_0_1",
                "toddler_1_3",
            ):
                return True
            if tag == "child" and patient.age_bracket.value in (
                "infant_0_1",
                "toddler_1_3",
                "child_4_11",
            ):
                return True
            if tag == "elderly" and patient.age_bracket.value == "elderly_65_plus":
                return True
            if tag == "immunocompromised" and patient.is_immunocompromised:
                return True
        return False

    @staticmethod
    def _build_answer_map(answers: list[FollowUpAnswer]) -> dict[str, Any]:
        m: dict[str, Any] = {}
        for a in answers:
            m[a.question_id] = a.answer_value
        return m
