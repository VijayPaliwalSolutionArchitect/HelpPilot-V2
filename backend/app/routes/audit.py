"""app/routes/audit.py — Immutable audit trail endpoints."""

from __future__ import annotations
from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from ..database.audit_repository import AuditRepository

router = APIRouter(prefix="/api/v1/audit", tags=["audit"])


def get_audit_repo(request: Request) -> AuditRepository:
    return request.app.state.audit_repo


@router.get("/logs")
def list_audit_logs(
    limit: int = Query(50, ge=1, le=200),
    actor: Optional[str] = Query(None),
    audit_repo: AuditRepository = Depends(get_audit_repo)
):
    return audit_repo.list_logs(limit=limit, actor=actor)
