"""
Rule-Based Condition Matching Engine.

Matches patient symptoms and follow-up answers against structured
condition definitions loaded from JSON. Produces a ranked list of
possible conditions with likelihood bands.

This engine uses deterministic scoring — no LLM is involved in
condition selection. The AI layer may later generate plain-language
explanations of the results, but cannot alter the rankings.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from app.schemas.assessment import ConditionLikelihood, PossibleCondition
from app.schemas.patient import PatientProfile, SymptomEntry
from app.schemas.session import FollowUpAnswer

logger = logging.getLogger(__name__)

LIKELIHOOD_RANK = {
    ConditionLikelihood.HIGH: 0,
    ConditionLikelihood.MODERATE: 1,
    ConditionLikelihood.LOW_BUT_SERIOUS: 2,
    ConditionLikelihood.POSSIBLE: 3,
}


class ConditionEngine:
    def __init__(self, conditions_path: Path | None = None):
        if conditions_path is None:
            conditions_path = (
                Path(__file__).parent.parent / "rules" / "conditions.json"
            )
        self._conditions: list[dict] = []
        self._load(conditions_path)

    def _load(self, path: Path) -> None:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self._conditions = data.get("conditions", [])
        logger.info("Loaded %d condition definitions", len(self._conditions))

    def assess(
        self,
        symptoms: list[SymptomEntry],
        patient: PatientProfile,
        answers: list[FollowUpAnswer],
        active_domains: list[str],
    ) -> list[PossibleCondition]:
        symptom_codes = {s.symptom_code for s in symptoms}
        answer_map = self._build_answer_map(answers)
        scored: list[tuple[float, PossibleCondition]] = []

        for cond in self._conditions:
            if cond["domain"] not in active_domains:
                continue
            score, matched = self._score_condition(cond, symptom_codes, answer_map)
            if score <= 0:
                continue
            likelihood = self._score_to_likelihood(score, cond.get("likelihood_base", "possible"))
            scored.append(
                (
                    score,
                    PossibleCondition(
                        condition_id=cond["condition_id"],
                        name=cond["name"],
                        likelihood=likelihood,
                        reasoning=cond.get("description", ""),
                        matching_symptoms=matched,
                        domain=cond["domain"],
                        is_serious=cond.get("is_serious", False),
                        seek_care_note=cond.get("seek_care_note", ""),
                    ),
                )
            )

        scored.sort(key=lambda x: (-x[0], LIKELIHOOD_RANK.get(x[1].likelihood, 99)))
        return [pc for _, pc in scored]

    def _score_condition(
        self,
        cond: dict,
        symptom_codes: set[str],
        answer_map: dict[str, Any],
    ) -> tuple[float, list[str]]:
        score = 0.0
        matched: list[str] = []

        req_symptoms = set(cond.get("matching_symptoms", []))
        overlap = symptom_codes & req_symptoms
        if not overlap:
            return 0.0, []
        score += len(overlap) * 2.0
        matched = list(overlap)

        supporting = cond.get("supporting_answers", {})
        for qid, accepted_vals in supporting.items():
            ans = answer_map.get(qid)
            if ans is not None:
                if isinstance(ans, list):
                    if set(ans) & set(accepted_vals):
                        score += 1.5
                elif ans in accepted_vals:
                    score += 1.5

        exclusion = cond.get("exclusion_answers", {})
        for qid, exclude_vals in exclusion.items():
            ans = answer_map.get(qid)
            if ans is not None:
                if isinstance(ans, list):
                    if set(ans) & set(exclude_vals):
                        return 0.0, []
                elif ans in exclude_vals:
                    return 0.0, []

        return score, matched

    @staticmethod
    def _score_to_likelihood(
        score: float, base: str
    ) -> ConditionLikelihood:
        if base == "high" and score >= 3.0:
            return ConditionLikelihood.HIGH
        if score >= 5.0:
            return ConditionLikelihood.HIGH
        if score >= 3.0:
            return ConditionLikelihood.MODERATE
        if base == "low_but_serious":
            return ConditionLikelihood.LOW_BUT_SERIOUS
        return ConditionLikelihood.POSSIBLE

    @staticmethod
    def _build_answer_map(answers: list[FollowUpAnswer]) -> dict[str, Any]:
        m: dict[str, Any] = {}
        for a in answers:
            m[a.question_id] = a.answer_value
        return m
