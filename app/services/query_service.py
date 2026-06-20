"""Health query processing with safety screening and multilingual support."""
import json
from typing import List, Optional
from pydantic import BaseModel, Field

from app.models.schemas import HealthQuery, HealthAnswer, SafetyLevel, Language, RetrievedContext
from app.services.llm_service import get_llm_service
from app.services.vector_store import get_vector_store_service
from app.services.translation_service import get_translation_service
from app.prompts.health_prompts import (
    SAFETY_SCREENING_SYSTEM,
    SAFETY_SCREENING_USER,
    HEALTH_ANSWER_SYSTEM,
    HEALTH_ANSWER_USER,
    EMERGENCY_RESPONSE_SYSTEM,
    EMERGENCY_RESPONSE_USER,
    OUT_OF_SCOPE_SYSTEM,
    OUT_OF_SCOPE_USER,
    HINDI_ANSWER_SYSTEM,
    HINDI_ANSWER_USER,
)
from app.config import get_settings

settings = get_settings()


class SafetyScreening(BaseModel):
    """Structured safety screening result."""
    safety_level: str = Field(pattern="^(safe|caution|urgent|out_of_scope)$")
    reasoning: str
    confidence: float = Field(ge=0.0, le=1.0)
    disclaimer: str
    recommended_action: str


class HealthAnswerData(BaseModel):
    """Structured health answer data."""
    answer: str
    confidence: float = Field(ge=0.0, le=1.0)
    needs_human_review: bool
    review_reason: Optional[str] = None
    sources_used: List[str]
    suggested_followup: Optional[List[str]] = None


class EmergencyResponse(BaseModel):
    """Structured emergency response."""
    answer: str
    confidence: float = 1.0
    needs_human_review: bool = True
    review_reason: str = "Emergency screening — requires immediate human triage"
    sources_used: List[str] = []
    emergency_instructions: str


class OutOfScopeResponse(BaseModel):
    """Structured out-of-scope response."""
    answer: str
    confidence: float = 1.0
    needs_human_review: bool = False
    review_reason: Optional[str] = None
    sources_used: List[str] = []
    redirect_to: str


class QueryService:
    """Service for processing health queries with safety and multilingual support."""

    def __init__(self):
        self.llm = get_llm_service()
        self.vector_store = get_vector_store_service()
        self.translation = get_translation_service()

    async def process_query(self, query: HealthQuery) -> HealthAnswer:
        """Process a health query through the full safety + answer pipeline."""

        # Step 1: Detect language
        detected_lang = self.translation.detect_language(query.question)
        query.detected_language = detected_lang

        # Step 2: Translate to English if needed
        english_question = query.question
        if detected_lang == Language.HINDI:
            english_question = await self.translation.translate_to_english(query.question)

        # Step 3: Safety screening
        screening = await self._screen_safety(english_question)

        # Step 4: Route based on safety level
        if screening.safety_level == "urgent":
            answer_data = await self._handle_emergency(english_question)
        elif screening.safety_level == "out_of_scope":
            answer_data = await self._handle_out_of_scope(english_question)
        else:
            # Step 5: Retrieve documents for safe/caution questions
            contexts = await self.vector_store.retrieve(english_question)
            answer_data = await self._answer_health_question(english_question, contexts)

        # Step 6: Build answer
        safety_level = SafetyLevel(screening.safety_level)
        confidence = round(answer_data.confidence, 3)
        needs_review = answer_data.needs_human_review or confidence < settings.min_confidence

        # Step 7: Translate answer to Hindi if needed
        hindi_answer = None
        if detected_lang == Language.HINDI and settings.enable_hindi:
            hindi_answer = await self.translation.translate_to_hindi(answer_data.answer)

        return HealthAnswer(
            query_id=query.query_id,
            original_language=detected_lang,
            answer_english=answer_data.answer,
            answer_hindi=hindi_answer,
            safety_level=safety_level,
            safety_disclaimer=screening.disclaimer,
            sources=[],  # Populated for non-emergency answers
            confidence=confidence,
            needs_human_review=needs_review,
            review_reason=answer_data.review_reason if needs_review else None,
            suggested_followup=answer_data.suggested_followup,
        )

    async def _screen_safety(self, question: str) -> SafetyScreening:
        """Screen question for safety level."""

        user_prompt = SAFETY_SCREENING_USER.format(question=question)

        return await self.llm.generate_structured(
            system_prompt=SAFETY_SCREENING_SYSTEM,
            user_prompt=user_prompt,
            response_model=SafetyScreening,
            temperature=0.0,
            max_tokens=500,
        )

    async def _answer_health_question(
        self,
        question: str,
        contexts: List[RetrievedContext],
    ) -> HealthAnswerData:
        """Answer a safe/caution health question using retrieved context."""

        context_text = self._format_contexts(contexts)
        user_prompt = HEALTH_ANSWER_USER.format(
            question=question,
            context=context_text,
        )

        return await self.llm.generate_structured(
            system_prompt=HEALTH_ANSWER_SYSTEM,
            user_prompt=user_prompt,
            response_model=HealthAnswerData,
            temperature=0.1,
            max_tokens=800,
        )

    async def _handle_emergency(self, question: str) -> EmergencyResponse:
        """Handle potentially urgent health questions."""

        user_prompt = EMERGENCY_RESPONSE_USER.format(question=question)

        return await self.llm.generate_structured(
            system_prompt=EMERGENCY_RESPONSE_SYSTEM,
            user_prompt=user_prompt,
            response_model=EmergencyResponse,
            temperature=0.0,
            max_tokens=600,
        )

    async def _handle_out_of_scope(self, question: str) -> OutOfScopeResponse:
        """Handle out-of-scope questions."""

        user_prompt = OUT_OF_SCOPE_USER.format(question=question)

        return await self.llm.generate_structured(
            system_prompt=OUT_OF_SCOPE_SYSTEM,
            user_prompt=user_prompt,
            response_model=OutOfScopeResponse,
            temperature=0.3,
            max_tokens=400,
        )

    @staticmethod
    def _format_contexts(contexts: List[RetrievedContext]) -> str:
        """Format retrieved contexts for prompt injection."""
        lines = []
        for i, ctx in enumerate(contexts, 1):
            lines.append(f"--- EXCERPT {i} ---")
            lines.append(f"Source: {ctx.document_name}, Page {ctx.page_number or 'N/A'}")
            lines.append(f"Text: {ctx.text}")
            lines.append("")
        return "
".join(lines)


_query_service: Optional[QueryService] = None

def get_query_service() -> QueryService:
    global _query_service
    if _query_service is None:
        _query_service = QueryService()
    return _query_service
