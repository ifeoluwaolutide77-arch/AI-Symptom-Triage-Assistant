"""
AI Reasoning Service — Provider-Agnostic Abstraction.

This service provides constrained AI assistance for:
  - Plain-language symptom summarization
  - Assessment explanation generation
  - Consultation summary prose

The AI layer CANNOT:
  - Override red-flag escalation decisions
  - Alter disposition levels
  - Fabricate certainty or diagnostic claims
  - Recommend treatments beyond those approved by the OTC engine

When AI is disabled or unavailable, the system falls back to
template-based output that is fully functional without LLM calls.
"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from pathlib import Path

from app.config import settings

logger = logging.getLogger(__name__)


class AIReasoningService(ABC):
    """Abstract interface for AI reasoning providers."""

    @abstractmethod
    async def generate_explanation(
        self,
        symptoms_summary: str,
        conditions: list[dict],
        disposition_level: str,
        patient_context: str,
    ) -> str:
        ...

    @abstractmethod
    async def generate_summary_prose(
        self,
        session_data: dict,
    ) -> str:
        ...


class MockAIService(AIReasoningService):
    """
    Template-based fallback when LLM is not available.
    Produces structured, safe output without any API calls.
    """

    async def generate_explanation(
        self,
        symptoms_summary: str,
        conditions: list[dict],
        disposition_level: str,
        patient_context: str,
    ) -> str:
        if not conditions:
            return (
                "Based on the information you provided, we were unable to match "
                "your symptoms to common conditions in our database. This does "
                "not mean nothing is wrong — please consult a healthcare "
                "professional for a thorough assessment."
            )

        lines = [
            "Based on the symptoms and information you provided, here is a "
            "summary of the assessment:\n"
        ]
        for i, c in enumerate(conditions, 1):
            name = c.get("name", "Unknown condition")
            reasoning = c.get("reasoning", "")
            likelihood = c.get("likelihood", "possible")
            lines.append(
                f"{i}. **{name}** (likelihood: {likelihood})\n"
                f"   {reasoning}\n"
            )

        lines.append(
            "\nPlease note: These are possible explanations to discuss with "
            "a healthcare professional — they are not confirmed diagnoses."
        )
        return "\n".join(lines)

    async def generate_summary_prose(self, session_data: dict) -> str:
        symptoms = session_data.get("symptoms", [])
        disposition = session_data.get("disposition", {})
        symptom_text = ", ".join(
            s.get("description") or s.get("symptom_code", "unknown")
            for s in symptoms
        )
        level = disposition.get("level", "unknown")
        headline = disposition.get("headline", "")

        return (
            f"The patient reported the following symptoms: {symptom_text}. "
            f"After structured assessment, the triage recommendation is: "
            f"{headline} ({level}). "
            f"Please refer to the detailed sections below for conditions "
            f"considered, red flags evaluated, and care recommendations."
        )


class OpenAIService(AIReasoningService):
    """OpenAI-backed implementation with safety-constrained prompts."""

    def __init__(self):
        self._prompts_dir = settings.prompts_dir

    def _load_prompt(self, name: str) -> str:
        path = self._prompts_dir / name
        if path.exists():
            return path.read_text(encoding="utf-8")
        return ""

    async def generate_explanation(
        self,
        symptoms_summary: str,
        conditions: list[dict],
        disposition_level: str,
        patient_context: str,
    ) -> str:
        try:
            from openai import AsyncOpenAI

            client = AsyncOpenAI(api_key=settings.openai_api_key)
            system_prompt = self._load_prompt("condition_explanation.txt")
            if not system_prompt:
                system_prompt = (
                    "You are a clinical triage support assistant. Provide a "
                    "clear, plain-language explanation of the assessment results. "
                    "Never claim diagnostic certainty. Always recommend consulting "
                    "a healthcare professional. Never recommend prescription "
                    "medication. Be concise and compassionate."
                )

            conditions_text = "\n".join(
                f"- {c.get('name', '?')}: {c.get('reasoning', '')}"
                for c in conditions
            )
            user_msg = (
                f"Patient context: {patient_context}\n"
                f"Reported symptoms: {symptoms_summary}\n"
                f"Disposition level: {disposition_level}\n"
                f"Possible conditions:\n{conditions_text}\n\n"
                f"Generate a brief, compassionate, non-diagnostic explanation "
                f"for the patient."
            )

            response = await client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_msg},
                ],
                max_tokens=500,
                temperature=0.3,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            logger.error("OpenAI explanation generation failed: %s", e)
            fallback = MockAIService()
            return await fallback.generate_explanation(
                symptoms_summary, conditions, disposition_level, patient_context
            )

    async def generate_summary_prose(self, session_data: dict) -> str:
        try:
            from openai import AsyncOpenAI

            client = AsyncOpenAI(api_key=settings.openai_api_key)
            system_prompt = self._load_prompt("summary_generation.txt")
            if not system_prompt:
                system_prompt = (
                    "You are generating a consultation summary for a symptom "
                    "triage session. Be factual, concise, and professional. "
                    "Never claim diagnostic certainty. Frame all conditions as "
                    "'possible' or 'to consider'. Include safety-net advice."
                )

            user_msg = (
                f"Session data:\n{str(session_data)[:3000]}\n\n"
                f"Generate a professional consultation summary overview paragraph."
            )

            response = await client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_msg},
                ],
                max_tokens=400,
                temperature=0.2,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            logger.error("OpenAI summary generation failed: %s", e)
            fallback = MockAIService()
            return await fallback.generate_summary_prose(session_data)


def get_ai_service() -> AIReasoningService:
    if settings.ai_enabled and settings.openai_api_key:
        logger.info("Using OpenAI AI reasoning service")
        return OpenAIService()
    logger.info("AI disabled or no API key — using mock/template AI service")
    return MockAIService()
