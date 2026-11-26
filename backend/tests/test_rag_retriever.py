"""backend/tests/test_rag_retriever.py — Tests for Grounded SOP retrieval & citation formatting."""

from __future__ import annotations
from app.rag.retriever import SOPRetriever
from app.rag.citation_formatter import format_citations


def test_retrieve_k8s_oom_sop(test_db):
    retriever = SOPRetriever(test_db)
    hits = retriever.retrieve("pod crashloopbackoff oomkilled exit code 137")
    assert len(hits) >= 1
    assert hits[0]["doc_id"] == "sop-k8s-oom"
    assert "Exit Code 137" in hits[0]["body"]
    assert hits[0]["confidence"] >= 0.80


def test_retrieve_vpn_reset_sop(test_db):
    retriever = SOPRetriever(test_db)
    hits = retriever.retrieve("corporate vpn okta handshake failed")
    assert len(hits) >= 1
    assert hits[0]["doc_id"] == "sop-vpn-reset"


def test_chat_endpoint_sop_retrieval_and_citations(client):
    r = client.post("/api/v1/chat", json={
        "user": "developer-ram@corp.internal",
        "query": "How do I fix pod crashloop backoff when memory is OOMKilled?",
        "department": "Engineering"
    })
    assert r.status_code == 200
    data = r.json()
    assert data["intent"] == "sop_retrieval"
    assert len(data["citations"]) >= 1
    assert data["citations"][0]["doc_id"] == "sop-k8s-oom"
    assert data["suggested_runbook"] == "rb-k8s-pod-restart"


def test_chat_endpoint_unresolved_query_fallback(client):
    r = client.post("/api/v1/chat", json={
        "user": "developer-ram@corp.internal",
        "query": "Where can I find free pizza in the cafeteria on Friday afternoon?",
        "department": "Engineering"
    })
    assert r.status_code == 200
    data = r.json()
    assert data["intent"] == "unresolved_fallback"
    assert len(data["citations"]) == 0
    assert "open an it service ticket" in data["answer"].lower()
