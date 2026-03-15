from __future__ import annotations

from enum import Enum
from datetime import datetime
from pydantic import BaseModel, Field
from uuid import uuid4

from .patient import PatientProfile, SymptomEntry


class SessionStatus(str, Enum):
    INTAKE = "intake"
    FOLLOW_UP = "follow_up"
    ASSESSING = "assessing"
    COMPLETED = "completed"
    ESCALATED = "escalated"


class FollowUpQuestionType(str, Enum):
    SINGLE_CHOICE = "single_choice"
    MULTI_CHOICE = "multi_choice"
    YES_NO = "yes_no"
    NUMERIC = "numeric"
    FREE_TEXT = "free_text"


class FollowUpQuestion(BaseModel):
    question_id: str
    question_text: str
    question_type: FollowUpQuestionType
    options: list[str] | None = None
    domain: str = ""
    is_safety_critical: bool = False
    help_text: str | None = None


class FollowUpAnswer(BaseModel):
    question_id: str
    answer_value: str | list[str]
    answered_at: datetime = Field(default_factory=datetime.utcnow)


class AssessmentSession(BaseModel):
    session_id: str = Field(default_factory=lambda: uuid4().hex[:16])
    created_at: datetime = Field(default_factory=datetime.utcnow)
    status: SessionStatus = SessionStatus.INTAKE
    patient_profile: PatientProfile | None = None
    symptoms: list[SymptomEntry] = Field(default_factory=list)
    follow_up_questions_asked: list[FollowUpQuestion] = Field(default_factory=list)
    follow_up_answers: list[FollowUpAnswer] = Field(default_factory=list)
    current_domains: list[str] = Field(default_factory=list)
    question_round: int = 0
    max_question_rounds: int = 4


class StartSessionRequest(BaseModel):
    patient_profile: PatientProfile
    symptoms: list[SymptomEntry] = Field(..., min_length=1)


class AnswerRequest(BaseModel):
    session_id: str
    answers: list[FollowUpAnswer]


class StartSessionResponse(BaseModel):
    session_id: str
    status: SessionStatus
    red_flags: list[dict] = Field(default_factory=list)
    escalation: dict | None = None
    follow_up_questions: list[FollowUpQuestion] = Field(default_factory=list)
    message: str = ""


class AnswerResponse(BaseModel):
    session_id: str
    status: SessionStatus
    red_flags: list[dict] = Field(default_factory=list)
    escalation: dict | None = None
    follow_up_questions: list[FollowUpQuestion] = Field(default_factory=list)
    assessment: dict | None = None
    message: str = ""
