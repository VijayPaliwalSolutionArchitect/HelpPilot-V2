"""app/ingestion/semantic_chunker.py — Code-aware and markdown heading chunker."""

from __future__ import annotations
import re
from typing import Dict, List


def chunk_markdown_sop(doc_id: str, title: str, text: str, max_chunk_tokens: int = 250) -> List[Dict[str, str]]:
    """Splits markdown documents along second-level headings (##) while preserving code blocks."""
    sections = re.split(r"\n(?=##\s+)", text)
    chunks = []
    chunk_index = 0

    for section in sections:
        section = section.strip()
        if not section:
            continue
        
        # Extract sub-heading if present
        first_line = section.split("\n")[0]
        heading = first_line.replace("#", "").strip() if first_line.startswith("#") else title
        
        chunks.append({
            "chunk_id": f"{doc_id}-c{chunk_index}",
            "doc_id": doc_id,
            "title": title,
            "section": heading,
            "content": section,
        })
        chunk_index += 1

    return chunks
