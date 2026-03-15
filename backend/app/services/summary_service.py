"""
Consultation Summary Builder.

Assembles the exportable consultation summary from session data,
assessment results, and AI-generated prose.
"""

from __future__ import annotations

from datetime import datetime

from app.schemas.summary import ConsultationSummary
from app.schemas.assessment import AssessmentResult
from app.schemas.session import AssessmentSession


def build_summary(
    session: AssessmentSession,
    assessment: AssessmentResult,
) -> ConsultationSummary:
    patient_ctx = {}
    if session.patient_profile:
        p = session.patient_profile
        patient_ctx = {
            "age_bracket": p.age_bracket.value,
            "age_years": p.age_years,
            "sex_at_birth": p.sex_at_birth.value,
            "is_pregnant": p.is_pregnant,
            "is_breastfeeding": p.is_breastfeeding,
            "known_allergies": p.known_allergies,
            "chronic_conditions": p.chronic_conditions,
            "current_medications": p.current_medications,
            "temperature_celsius": p.temperature_celsius,
            "is_immunocompromised": p.is_immunocompromised,
        }

    presenting = [
        {
            "symptom_code": s.symptom_code,
            "description": s.description,
            "duration_hours": s.duration_hours,
            "severity": s.severity,
            "onset": s.onset,
        }
        for s in session.symptoms
    ]

    follow_ups = [
        {"question_id": a.question_id, "answer": a.answer_value}
        for a in session.follow_up_answers
    ]

    conditions = [
        {
            "name": c.name,
            "likelihood": c.likelihood.value,
            "reasoning": c.reasoning,
            "is_serious": c.is_serious,
        }
        for c in assessment.possible_conditions
    ]

    red_flags = [
        {
            "rule_id": rf.rule_id,
            "name": rf.rule_name,
            "severity": rf.severity.value,
            "message": rf.user_message,
            "action": rf.recommended_action,
        }
        for rf in assessment.red_flag_results
    ]

    otc = assessment.otc_suggestions

    disposition_dict = {
        "level": assessment.disposition.level.value,
        "headline": assessment.disposition.headline,
        "explanation": assessment.disposition.explanation,
    }

    return ConsultationSummary(
        session_id=session.session_id,
        generated_at=datetime.utcnow(),
        patient_context=patient_ctx,
        presenting_symptoms=presenting,
        follow_up_responses=follow_ups,
        assessment_overview=assessment.ai_explanation,
        possible_conditions=conditions,
        red_flags_identified=red_flags,
        red_flags_absent=len(red_flags) == 0,
        triage_disposition=disposition_dict,
        otc_suggestions=otc,
        supportive_care=[],
        safety_net_advice=assessment.disposition.safety_net_advice,
        ai_explanation=assessment.ai_explanation,
    )
