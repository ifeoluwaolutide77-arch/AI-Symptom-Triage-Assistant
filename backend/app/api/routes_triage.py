"""
Triage API Routes.

POST /api/triage/start    — Begin a new session
POST /api/triage/answer   — Submit follow-up answers
POST /api/triage/complete — Force-complete and get assessment
GET  /api/triage/summary/{session_id} — Get exportable summary
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.schemas.session import StartSessionRequest, AnswerRequest
from app.engines.triage_orchestrator import TriageOrchestrator
from app.services.summary_service import build_summary
from app.schemas.assessment import AssessmentResult

router = APIRouter(prefix="/api/triage", tags=["triage"])

orchestrator = TriageOrchestrator()


@router.post("/start")
async def start_session(req: StartSessionRequest):
    result = orchestrator.start_session(req.patient_profile, req.symptoms)
    return result


@router.post("/answer")
async def submit_answers(req: AnswerRequest):
    result = orchestrator.process_answers(req.session_id, req.answers)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


@router.post("/complete/{session_id}")
async def complete_session(session_id: str):
    result = await orchestrator.complete_session(session_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


@router.get("/summary/{session_id}")
async def get_summary(session_id: str):
    session = orchestrator.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")

    explanation = await orchestrator.generate_explanation(session_id)

    from app.engines.red_flag_engine import RedFlagEngine
    from app.engines.condition_engine import ConditionEngine
    from app.engines.otc_engine import OTCEngine
    from app.engines.disposition_engine import DispositionEngine

    rf_engine = RedFlagEngine()
    cond_engine = ConditionEngine()
    otc_engine = OTCEngine()
    disp_engine = DispositionEngine()

    red_flags = rf_engine.evaluate(
        session.symptoms, session.patient_profile, session.follow_up_answers
    )
    conditions = cond_engine.assess(
        session.symptoms,
        session.patient_profile,
        session.follow_up_answers,
        session.current_domains,
    )
    disposition = disp_engine.determine(red_flags, conditions, session.patient_profile)
    symptom_codes = [s.symptom_code for s in session.symptoms]
    otc = otc_engine.recommend(symptom_codes, session.patient_profile, red_flags)

    assessment = AssessmentResult(
        session_id=session_id,
        disposition=disposition,
        possible_conditions=conditions,
        red_flag_results=red_flags,
        otc_suggestions=[s.model_dump() for s in otc],
        ai_explanation=explanation,
    )

    summary = build_summary(session, assessment)
    return summary.model_dump()
