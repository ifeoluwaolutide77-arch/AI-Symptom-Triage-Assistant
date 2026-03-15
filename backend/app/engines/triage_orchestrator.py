"""
Triage Orchestrator.

Coordinates all engines through the assessment pipeline:
  1. Red Flag Engine — deterministic safety check
  2. Follow-Up Engine — structured question selection
  3. Condition Engine — rule-based condition matching
  4. OTC Engine — gated recommendations
  5. Disposition Engine — final triage level assignment
  6. AI Service — constrained explanation generation

The orchestrator manages session state and enforces the invariant
that red-flag escalation can never be downgraded.
"""

from __future__ import annotations

import logging
from typing import Any

from app.schemas.assessment import AssessmentResult, DispositionLevel, RedFlagResult
from app.schemas.patient import PatientProfile, SymptomEntry
from app.schemas.session import (
    AssessmentSession,
    FollowUpAnswer,
    FollowUpQuestion,
    SessionStatus,
)
from app.engines.red_flag_engine import RedFlagEngine
from app.engines.followup_engine import FollowUpEngine
from app.engines.condition_engine import ConditionEngine
from app.engines.otc_engine import OTCEngine
from app.engines.disposition_engine import DispositionEngine
from app.services.ai_service import AIReasoningService, get_ai_service
from app.services.audit_service import log_event
from app.schemas.audit import AuditEventType

logger = logging.getLogger(__name__)


class TriageOrchestrator:
    def __init__(self):
        self._red_flag_engine = RedFlagEngine()
        self._followup_engine = FollowUpEngine()
        self._condition_engine = ConditionEngine()
        self._otc_engine = OTCEngine()
        self._disposition_engine = DispositionEngine()
        self._ai_service: AIReasoningService = get_ai_service()
        self._sessions: dict[str, AssessmentSession] = {}

    def start_session(
        self, patient: PatientProfile, symptoms: list[SymptomEntry]
    ) -> dict[str, Any]:
        session = AssessmentSession(
            patient_profile=patient,
            symptoms=symptoms,
            status=SessionStatus.INTAKE,
        )
        self._sessions[session.session_id] = session

        log_event(session.session_id, AuditEventType.SESSION_STARTED, {
            "symptom_count": len(symptoms),
            "age_bracket": patient.age_bracket.value,
        })

        # Initial red-flag check
        red_flags = self._red_flag_engine.evaluate(symptoms, patient)
        if red_flags:
            log_event(session.session_id, AuditEventType.RED_FLAG_TRIGGERED, {
                "count": len(red_flags),
                "highest": red_flags[0].severity.value,
            })

        highest = self._red_flag_engine.get_highest_severity(red_flags)
        if highest == DispositionLevel.EMERGENCY_NOW:
            session.status = SessionStatus.ESCALATED
            return self._build_escalation_response(session, red_flags)

        # Identify domains and get follow-up questions
        domains = self._followup_engine.identify_domains(symptoms)
        session.current_domains = domains

        escalation_domains = [
            d for d in domains if self._followup_engine.is_escalation_only_domain(d)
        ]
        if escalation_domains:
            session.status = SessionStatus.ESCALATED
            if not red_flags:
                red_flags = [
                    RedFlagResult(
                        rule_id="DOMAIN-ESCALATION",
                        rule_name=f"Escalation-only domain: {', '.join(escalation_domains)}",
                        severity=DispositionLevel.EMERGENCY_NOW,
                        user_message=(
                            "The symptoms you reported (chest pain, breathing difficulty) "
                            "require immediate medical attention. This tool cannot safely "
                            "assess these symptoms — please seek emergency care."
                        ),
                        clinical_rationale="Chest/breathing symptoms always escalated.",
                        recommended_action="Call emergency services or go to the emergency department.",
                        matched_symptoms=[s.symptom_code for s in symptoms],
                    )
                ]
            return self._build_escalation_response(session, red_flags)

        questions = self._followup_engine.get_questions(domains, [])
        session.follow_up_questions_asked = questions
        session.status = SessionStatus.FOLLOW_UP
        session.question_round = 1

        log_event(session.session_id, AuditEventType.FOLLOW_UP_ASKED, {
            "domains": domains,
            "question_count": len(questions),
        })

        return {
            "session_id": session.session_id,
            "status": session.status.value,
            "red_flags": [rf.model_dump() for rf in red_flags],
            "escalation": None,
            "follow_up_questions": [q.model_dump() for q in questions],
            "message": (
                "Please answer the following questions to help us better "
                "understand your symptoms."
                + (
                    " Some caution flags were noted — please answer carefully."
                    if red_flags
                    else ""
                )
            ),
        }

    def process_answers(
        self, session_id: str, answers: list[FollowUpAnswer]
    ) -> dict[str, Any]:
        session = self._sessions.get(session_id)
        if session is None:
            return {"error": "Session not found", "session_id": session_id}

        session.follow_up_answers.extend(answers)
        log_event(session_id, AuditEventType.FOLLOW_UP_ANSWERED, {
            "answers_count": len(answers),
            "round": session.question_round,
        })

        # Re-check red flags with new answers
        red_flags = self._red_flag_engine.evaluate(
            session.symptoms, session.patient_profile, session.follow_up_answers
        )
        if red_flags:
            log_event(session_id, AuditEventType.RED_FLAG_TRIGGERED, {
                "count": len(red_flags),
                "highest": red_flags[0].severity.value,
            })

        highest = self._red_flag_engine.get_highest_severity(red_flags)
        if highest == DispositionLevel.EMERGENCY_NOW:
            session.status = SessionStatus.ESCALATED
            return self._build_escalation_response(session, red_flags)

        # Check if we should ask more questions or complete
        if session.question_round < session.max_question_rounds:
            more_questions = self._followup_engine.get_questions(
                session.current_domains,
                session.follow_up_answers,
                max_per_domain=4,
            )
            if more_questions:
                session.follow_up_questions_asked.extend(more_questions)
                session.question_round += 1
                return {
                    "session_id": session_id,
                    "status": SessionStatus.FOLLOW_UP.value,
                    "red_flags": [rf.model_dump() for rf in red_flags],
                    "escalation": None,
                    "follow_up_questions": [q.model_dump() for q in more_questions],
                    "assessment": None,
                    "message": "A few more questions to help refine the assessment.",
                }

        # Complete assessment
        return self._complete_assessment(session, red_flags)

    async def complete_session(self, session_id: str) -> dict[str, Any]:
        session = self._sessions.get(session_id)
        if session is None:
            return {"error": "Session not found"}

        red_flags = self._red_flag_engine.evaluate(
            session.symptoms, session.patient_profile, session.follow_up_answers
        )
        return self._complete_assessment(session, red_flags)

    def _complete_assessment(
        self,
        session: AssessmentSession,
        red_flags: list[RedFlagResult],
    ) -> dict[str, Any]:
        session.status = SessionStatus.ASSESSING

        conditions = self._condition_engine.assess(
            session.symptoms,
            session.patient_profile,
            session.follow_up_answers,
            session.current_domains,
        )

        escalation_domains = [
            d
            for d in session.current_domains
            if self._followup_engine.is_escalation_only_domain(d)
        ]

        disposition = self._disposition_engine.determine(
            red_flags, conditions, session.patient_profile, escalation_domains
        )

        symptom_codes = [s.symptom_code for s in session.symptoms]
        otc_suggestions = self._otc_engine.recommend(
            symptom_codes, session.patient_profile, red_flags, escalation_domains
        )

        log_event(session.session_id, AuditEventType.ASSESSMENT_GENERATED, {
            "disposition": disposition.level.value,
            "condition_count": len(conditions),
            "red_flag_count": len(red_flags),
            "otc_count": len(otc_suggestions),
        })

        session.status = SessionStatus.COMPLETED

        assessment = AssessmentResult(
            session_id=session.session_id,
            disposition=disposition,
            possible_conditions=conditions,
            red_flag_results=red_flags,
            otc_suggestions=[s.model_dump() for s in otc_suggestions],
            ai_explanation="",
        )

        return {
            "session_id": session.session_id,
            "status": session.status.value,
            "red_flags": [rf.model_dump() for rf in red_flags],
            "escalation": (
                {
                    "level": red_flags[0].severity.value,
                    "message": red_flags[0].user_message,
                }
                if red_flags
                else None
            ),
            "follow_up_questions": [],
            "assessment": assessment.model_dump(),
            "message": "Assessment complete.",
        }

    async def generate_explanation(self, session_id: str) -> str:
        session = self._sessions.get(session_id)
        if session is None:
            return ""
        red_flags = self._red_flag_engine.evaluate(
            session.symptoms, session.patient_profile, session.follow_up_answers
        )
        conditions = self._condition_engine.assess(
            session.symptoms,
            session.patient_profile,
            session.follow_up_answers,
            session.current_domains,
        )
        disposition = self._disposition_engine.determine(
            red_flags, conditions, session.patient_profile
        )
        symptoms_text = ", ".join(s.symptom_code for s in session.symptoms)
        patient_text = f"Age: {session.patient_profile.age_bracket.value}"
        conds_dict = [{"name": c.name, "reasoning": c.reasoning, "likelihood": c.likelihood.value} for c in conditions]

        explanation = await self._ai_service.generate_explanation(
            symptoms_text, conds_dict, disposition.level.value, patient_text
        )
        log_event(session_id, AuditEventType.AI_CALLED, {"purpose": "explanation"})
        return explanation

    def get_session(self, session_id: str) -> AssessmentSession | None:
        return self._sessions.get(session_id)

    def _build_escalation_response(
        self,
        session: AssessmentSession,
        red_flags: list[RedFlagResult],
    ) -> dict[str, Any]:
        disposition = self._disposition_engine.determine(
            red_flags, [], session.patient_profile
        )
        assessment = AssessmentResult(
            session_id=session.session_id,
            disposition=disposition,
            possible_conditions=[],
            red_flag_results=red_flags,
            otc_suggestions=[],
            ai_explanation="",
        )
        return {
            "session_id": session.session_id,
            "status": session.status.value,
            "red_flags": [rf.model_dump() for rf in red_flags],
            "escalation": {
                "level": red_flags[0].severity.value,
                "message": red_flags[0].user_message,
            },
            "follow_up_questions": [],
            "assessment": assessment.model_dump(),
            "message": red_flags[0].recommended_action,
        }
