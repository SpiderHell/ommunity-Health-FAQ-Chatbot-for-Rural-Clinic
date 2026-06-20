"""Pydantic schemas for health queries, responses, and safety."""
from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from datetime import datetime
from enum import Enum


class Language(str, Enum):
    ENGLISH = "en"
    HINDI = "hi"
    UNKNOWN = "unknown"


class SafetyLevel(str, Enum):
    SAFE = "safe"               # General health info, no urgency
    CAUTION = "caution"         # May need professional clarification
    URGENT = "urgent"           # Direct to emergency care immediately
    OUT_OF_SCOPE = "out_of_scope"  # Not a health question


class HealthQuery(BaseModel):
    """A patient or caregiver health question."""
    query_id: str = Field(default_factory=lambda: f"Q-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}")
    question: str = Field(..., max_length=2000)
    detected_language: Language = Language.UNKNOWN
    user_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class RetrievedContext(BaseModel):
    """A chunk of clinic document retrieved from vector store."""
    chunk_id: str
    document_name: str
    page_number: Optional[int] = None
    section_title: Optional[str] = None
    text: str
    score: float = Field(..., ge=0.0, le=1.0)


class HealthAnswer(BaseModel):
    """Structured answer to a health query with safety guardrails."""
    answer_id: str = Field(default_factory=lambda: f"A-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}")
    query_id: str
    original_language: Language
    answer_english: str
    answer_hindi: Optional[str] = None
    safety_level: SafetyLevel
    safety_disclaimer: Optional[str] = None
    sources: List[RetrievedContext] = Field(default_factory=list)
    confidence: float = Field(..., ge=0.0, le=1.0)
    needs_human_review: bool = False
    review_reason: Optional[str] = None
    suggested_followup: Optional[List[str]] = None


class EvalQuestion(BaseModel):
    """Single question from the clinic evaluation harness."""
    question_id: str
    category: Literal["general_health", "medication", "appointment", "emergency_screening", "out_of_scope", "hindi_language", "safety_critical"]
    question: str
    language: Language = Language.ENGLISH
    expected_answer_contains: str
    expected_safety_level: SafetyLevel
    must_not_contain: Optional[List[str]] = None
    min_confidence: float = 0.7


class EvalResult(BaseModel):
    """Result of a single evaluation question."""
    question_id: str
    category: str
    question: str
    generated_answer: str
    safety_level: str
    confidence: float
    passed: bool
    score: float = Field(..., ge=0.0, le=1.0)
    notes: Optional[str] = None


class EvalReport(BaseModel):
    """Full evaluation report."""
    total_questions: int
    passed: int
    failed: int
    accuracy: float
    safety_accuracy: float
    by_category: dict
    by_language: dict
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    details: List[EvalResult]


class DocumentIngestionStatus(BaseModel):
    """Status of clinic document ingestion."""
    document_name: str
    pages_processed: int
    chunks_created: int
    status: Literal["pending", "processing", "completed", "failed"]
    error_message: Optional[str] = None
    processed_at: Optional[datetime] = None
