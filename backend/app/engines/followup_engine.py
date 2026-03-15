"""
Structured Follow-Up Question Engine.

Selects follow-up questions from symptom-domain question trees loaded
from JSON. The AI layer may later refine phrasing but CANNOT alter
the tree structure, skip safety-critical questions, or change
branching logic.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from app.schemas.session import FollowUpAnswer, FollowUpQuestion, FollowUpQuestionType
from app.schemas.patient import SymptomEntry

logger = logging.getLogger(__name__)


class FollowUpEngine:
    """Walks domain-specific question trees to select next questions."""

    def __init__(self, domains_path: Path | None = None):
        if domains_path is None:
            domains_path = (
                Path(__file__).parent.parent / "rules" / "symptom_domains.json"
            )
        self._domains: dict = {}
        self._load(domains_path)

    def _load(self, path: Path) -> None:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self._domains = data.get("domains", {})
        logger.info("Loaded %d symptom domains", len(self._domains))

    @property
    def domain_keys(self) -> list[str]:
        return list(self._domains.keys())

    def identify_domains(self, symptoms: list[SymptomEntry]) -> list[str]:
        """Return the set of symptom domains relevant to the reported symptoms."""
        codes = {s.symptom_code for s in symptoms}
        matched: list[str] = []
        for key, domain in self._domains.items():
            entry = set(domain.get("entry_symptoms", []))
            if codes & entry:
                matched.append(key)
        return matched

    def get_questions(
        self,
        domains: list[str],
        already_answered: list[FollowUpAnswer],
        max_per_domain: int = 6,
    ) -> list[FollowUpQuestion]:
        """
        Collect the next batch of follow-up questions from the identified
        domains, skipping questions already answered.
        """
        answered_ids = {a.question_id for a in already_answered}
        questions: list[FollowUpQuestion] = []
        seen_ids: set[str] = set()

        for domain_key in domains:
            domain = self._domains.get(domain_key)
            if domain is None:
                continue
            count = 0
            for q_raw in domain.get("questions", []):
                qid = q_raw["question_id"]
                if qid in answered_ids or qid in seen_ids:
                    continue
                questions.append(
                    FollowUpQuestion(
                        question_id=qid,
                        question_text=q_raw["question_text"],
                        question_type=FollowUpQuestionType(q_raw["question_type"]),
                        options=q_raw.get("options"),
                        domain=domain_key,
                        is_safety_critical=q_raw.get("is_safety_critical", False),
                        help_text=q_raw.get("help_text"),
                    )
                )
                seen_ids.add(qid)
                count += 1
                if count >= max_per_domain:
                    break

        return questions

    def is_escalation_only_domain(self, domain_key: str) -> bool:
        domain = self._domains.get(domain_key, {})
        return domain.get("always_escalate", False)

    def get_domain_label(self, domain_key: str) -> str:
        domain = self._domains.get(domain_key, {})
        return domain.get("label", domain_key)
