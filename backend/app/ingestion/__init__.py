"""Ingestion package for engineering SOPs and Markdown manuals."""

from .semantic_chunker import chunk_markdown_sop

__all__ = ["chunk_markdown_sop"]
