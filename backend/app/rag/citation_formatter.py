"""app/rag/citation_formatter.py — Formats verifiable citations for helpdesk answers."""

from __future__ import annotations
from typing import Any, Dict, List


def format_citations(retrieved_docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    citations = []
    for doc in retrieved_docs:
        citations.append({
            "doc_id": doc["doc_id"],
            "title": doc["title"],
            "category": doc["category"],
            "confidence": doc.get("confidence", 0.85),
            "snippet": doc["body"][:200] + "...",
        })
    return citations
