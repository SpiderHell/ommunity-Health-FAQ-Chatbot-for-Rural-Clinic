"""FastAPI application entry point."""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from app.models.schemas import HealthQuery, HealthAnswer, Language
from app.agents.workflow import health_agent, HealthWorkflowState
from app.services.vector_store import get_vector_store_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize vector store on startup."""
    vs = get_vector_store_service()
    await vs.load_or_create()
    yield


app = FastAPI(
    title="Community Health FAQ Chatbot",
    description="Multilingual AI Health Assistant for Rural Clinic",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    question: str
    user_id: Optional[str] = None


class AskResponse(BaseModel):
    answer: str
    answer_hindi: Optional[str] = None
    detected_language: str
    safety_level: str
    safety_disclaimer: Optional[str] = None
    confidence: float
    needs_human_review: bool
    sources: list


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "community-health-chatbot"}


@app.post("/api/ask", response_model=AskResponse)
async def ask_question(request: AskRequest):
    """Ask a health question — supports English and Hindi."""

    query = HealthQuery(
        question=request.question,
        user_id=request.user_id,
    )

    initial_state = HealthWorkflowState(
        query=query,
        answer=None,
        error=None,
    )

    result = await health_agent.ainvoke(initial_state)

    if result.get("error"):
        raise HTTPException(status_code=500, detail=result["error"])

    answer = result["answer"]

    return AskResponse(
        answer=answer.answer_english,
        answer_hindi=answer.answer_hindi,
        detected_language=answer.original_language.value,
        safety_level=answer.safety_level.value,
        safety_disclaimer=answer.safety_disclaimer,
        confidence=answer.confidence,
        needs_human_review=answer.needs_human_review,
        sources=[{
            "document": s.document_name,
            "page": s.page_number,
            "text": s.text[:200],
            "score": s.score,
        } for s in answer.sources],
    )


@app.post("/api/ingest")
async def ingest_documents():
    """Trigger ingestion of all clinic PDFs."""
    vs = get_vector_store_service()
    results = await vs.ingest_all_pdfs()
    return {"status": "completed", "results": results}


@app.get("/api/stats")
async def get_stats():
    """Get vector store statistics."""
    vs = get_vector_store_service()
    stats = await vs.get_stats()
    return stats


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
