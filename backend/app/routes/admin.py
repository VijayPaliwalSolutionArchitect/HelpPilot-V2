"""app/routes/admin.py — Fleet telemetry, SLA performance metrics, and model budget router."""

from __future__ import annotations
from fastapi import APIRouter, Depends, Request
from ..database.ticket_repository import TicketRepository
from ..database.runbook_repository import RunbookRepository
from ..llm.router import global_router
from ..config import settings

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


def get_ticket_repo(request: Request) -> TicketRepository:
    return request.app.state.ticket_repo


def get_runbook_repo(request: Request) -> RunbookRepository:
    return request.app.state.runbook_repo


@router.get("/stats")
def get_fleet_stats(
    ticket_repo: TicketRepository = Depends(get_ticket_repo),
    runbook_repo: RunbookRepository = Depends(get_runbook_repo)
):
    ticket_metrics = ticket_repo.get_ticket_metrics()
    pending_approvals = runbook_repo.list_pending_approvals()
    ledger = global_router.ledger.get_summary()

    return {
        "service": "HelpPilot V2",
        "version": settings.app_version,
        "tickets": ticket_metrics,
        "pending_two_man_approvals": len(pending_approvals),
        "total_ai_spend_usd": ledger["total_spend_usd"],
        "total_ai_calls": ledger["total_calls"],
        "sla_thresholds": {
            "p1_critical_minutes": settings.sla_p1_critical_minutes,
            "p2_high_minutes": settings.sla_p2_high_minutes,
            "p3_medium_minutes": settings.sla_p3_medium_minutes,
            "p4_low_minutes": settings.sla_p4_low_minutes,
        },
    }


@router.get("/models")
def get_model_budget_overview():
    return {
        "pools": global_router.pools,
        "ledger": global_router.ledger.get_summary(),
        "tenant_caps": global_router.tenant_hard_caps,
        "tenant_spend": global_router.tenant_current_spend,
    }
