"""LangGraph-based health query workflow with safety screening."""
from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END

from app.models.schemas import HealthQuery, HealthAnswer
from app.services.query_service import get_query_service


class HealthWorkflowState(TypedDict):
    """Shared state across the LangGraph workflow."""
    query: HealthQuery
    answer: Optional[HealthAnswer]
    error: Optional[str]


async def process_query_node(state: HealthWorkflowState) -> dict:
    """Node: Process health query with safety screening and multilingual support."""
    try:
        service = get_query_service()
        answer = await service.process_query(state["query"])
        return {"answer": answer, "error": None}
    except Exception as e:
        return {"error": f"Query processing failed: {str(e)}"}


# Build the graph
workflow = StateGraph(HealthWorkflowState)
workflow.add_node("process_query", process_query_node)
workflow.set_entry_point("process_query")
workflow.add_edge("process_query", END)

health_agent = workflow.compile()
