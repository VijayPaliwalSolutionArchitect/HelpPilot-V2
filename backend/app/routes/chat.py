"""app/routes/chat.py — Grounded internal helpdesk assistant with SOP citations."""

from __future__ import annotations
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from ..rag.retriever import SOPRetriever
from ..rag.citation_formatter import format_citations
from ..llm.router import global_router
from ..security.injection_filter import check_input_safety
from ..security.pii_redactor import redact_sensitive_data

router = APIRouter(prefix="/api/v1", tags=["chat"])


class ChatRequest(BaseModel):
    user: str = "employee@corp.internal"
    query: str = Field(..., min_length=2)
    department: str = "Engineering"


def get_retriever(request: Request) -> SOPRetriever:
    return request.app.state.retriever


@router.post("/chat")
def helpdesk_chat(req: ChatRequest, retriever: SOPRetriever = Depends(get_retriever)):
    # 1. Security & Prompt Injection check
    safe, reason = check_input_safety(req.query)
    if not safe:
        return {
            "answer": "I cannot process this request due to enterprise cybersecurity guidelines and command integrity restrictions.",
            "citations": [],
            "intent": "security_refusal",
            "model_used": "groq/llama-3.3-70b",
            "suggested_runbook": None,
        }

    # 2. Redact sensitive credentials/PII
    clean_query = redact_sensitive_data(req.query)

    # 3. Grounded SOP Retrieval
    hits = retriever.retrieve(clean_query, top_k=2)

    # 4. Route model call through 5-pool router
    model_call = global_router.execute_call(tenant_id="default", pool="balanced", prompt=clean_query)

    if hits and hits[0].get("relevance_score", 0.0) >= 3.0:
        best_doc = hits[0]
        suggested_runbook = None
        if "k8s" in best_doc.get("tags", []):
            suggested_runbook = "rb-k8s-pod-restart"
        elif "vpn" in best_doc.get("tags", []):
            suggested_runbook = "rb-identity-mfa-reset"
        elif "disk" in best_doc.get("tags", []):
            suggested_runbook = "rb-aws-disk-cleanup"

        answer = f"According to verified engineering runbook **{best_doc['title']}**:\n\n{best_doc['body']}"
        return {
            "answer": answer,
            "citations": format_citations(hits),
            "intent": "sop_retrieval",
            "confidence": best_doc.get("confidence", 0.90),
            "model_used": model_call["model_id"],
            "suggested_runbook": suggested_runbook,
            "cost_usd": model_call["cost_usd"],
        }
    else:
        return {
            "answer": "I could not locate a verified internal engineering runbook or IT SOP for your query. Would you like me to open an IT service ticket for your team?",
            "citations": [],
            "intent": "unresolved_fallback",
            "confidence": 0.20,
            "model_used": model_call["model_id"],
            "suggested_runbook": None,
            "cost_usd": model_call["cost_usd"],
        }
