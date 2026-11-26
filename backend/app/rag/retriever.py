"""app/rag/retriever.py — Grounded retrieval engine over engineering SOPs with token weighting."""

from __future__ import annotations
import json
import re
from typing import Any, Dict, List, Tuple
from ..database.connection import Database


STOPWORDS = {
    "a", "an", "the", "in", "on", "at", "to", "for", "of", "and", "or", "is", "are",
    "was", "were", "where", "can", "i", "how", "do", "what", "which", "with", "this", "that"
}


def _tokenize(text: str) -> set[str]:
    tokens = set(re.findall(r"[a-z0-9_\-]+", text.lower()))
    return tokens - STOPWORDS


class SOPRetriever:
    """Retrieves grounded operating runbooks matching employee and DevOps incident queries."""

    def __init__(self, db: Database):
        self.db = db

    def retrieve(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        cur = self.db.conn.cursor()
        cur.execute("SELECT doc_id, title, category, tags, body FROM sop_documents")
        docs = [dict(r) for r in cur.fetchall()]

        q_tokens = _tokenize(query)
        if not q_tokens:
            return []

        scored: List[Tuple[float, Dict[str, Any]]] = []
        for doc in docs:
            b_tokens = _tokenize(doc["body"])
            t_tokens = _tokenize(doc["title"])
            tags = set(json.loads(doc["tags"]))

            body_match = len(q_tokens & b_tokens)
            title_match = len(q_tokens & t_tokens) * 2.0
            tag_match = len(q_tokens & tags) * 3.0

            total_score = body_match + title_match + tag_match
            if total_score > 0:
                confidence = min(1.0, 0.45 + (total_score * 0.08))
                doc_copy = doc.copy()
                doc_copy["relevance_score"] = round(total_score, 2)
                doc_copy["confidence"] = round(confidence, 2)
                scored.append((total_score, doc_copy))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in scored[:top_k]]
