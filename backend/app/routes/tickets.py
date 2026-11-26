"""app/routes/tickets.py — ITSM ticket endpoints with automated severity triage and on-call escalation."""

from __future__ import annotations
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field

from ..database.ticket_repository import TicketRepository
from ..database.audit_repository import AuditRepository
from ..itsm.severity_engine import classify_incident
from ..itsm.oncall_router import trigger_oncall_page
from ..security.pii_redactor import redact_sensitive_data
from ..security.injection_filter import check_input_safety

router = APIRouter(prefix="/api/v1/tickets", tags=["tickets"])


class TicketCreateRequest(BaseModel):
    title: str = Field(..., min_length=3)
    description: str = Field(..., min_length=5)
    requester: str = Field(..., description="Employee username or email")
    department: str = "Engineering"
    category: Optional[str] = None
    override_priority: Optional[str] = None


class TicketUpdateRequest(BaseModel):
    status: str
    assigned_agent: Optional[str] = None
    root_cause: Optional[str] = None
    resolution_notes: Optional[str] = None


def get_ticket_repo(request: Request) -> TicketRepository:
    return request.app.state.ticket_repo


def get_audit_repo(request: Request) -> AuditRepository:
    return request.app.state.audit_repo


@router.post("")
def create_ticket(
    req: TicketCreateRequest,
    ticket_repo: TicketRepository = Depends(get_ticket_repo),
    audit_repo: AuditRepository = Depends(get_audit_repo)
):
    # Security check on input
    safe, reason = check_input_safety(f"{req.title} {req.description}")
    if not safe:
        raise HTTPException(status_code=400, detail=reason)

    # Redact sensitive credentials/PII
    clean_desc = redact_sensitive_data(req.description)

    # Automated ITIL classification
    auto_priority, auto_team, conf = classify_incident(f"{req.title} {clean_desc}")
    priority = req.override_priority or auto_priority
    category = req.category or ("infrastructure" if "SRE" in auto_team else "software")

    ticket = ticket_repo.create_ticket(
        title=req.title,
        description=clean_desc,
        requester=req.requester,
        department=req.department,
        category=category,
        priority=priority,
        assigned_team=auto_team,
    )

    # If P1 Critical, automatically trigger on-call page and war room
    oncall_details = None
    if priority == "P1_CRITICAL":
        oncall_details = trigger_oncall_page(ticket["ticket_id"], priority, req.title)

    audit_repo.log(
        actor=req.requester,
        role="EMPLOYEE",
        action="ticket:create",
        resource=ticket["ticket_id"],
        status="ALLOWED",
        details={"priority": priority, "assigned_team": auto_team, "confidence": conf}
    )

    res = dict(ticket)
    if oncall_details:
        res["oncall_escalation"] = oncall_details
    return res


@router.get("")
def list_tickets(
    status: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    ticket_repo: TicketRepository = Depends(get_ticket_repo)
):
    return ticket_repo.list_tickets(status=status, priority=priority)


@router.get("/{ticket_id}")
def get_ticket(ticket_id: str, ticket_repo: TicketRepository = Depends(get_ticket_repo)):
    t = ticket_repo.get_ticket(ticket_id)
    if not t:
        raise HTTPException(status_code=404, detail=f"Ticket {ticket_id} not found")
    return t


@router.patch("/{ticket_id}")
def update_ticket(
    ticket_id: str,
    req: TicketUpdateRequest,
    ticket_repo: TicketRepository = Depends(get_ticket_repo),
    audit_repo: AuditRepository = Depends(get_audit_repo)
):
    t = ticket_repo.update_ticket_status(
        ticket_id=ticket_id,
        status=req.status,
        assigned_agent=req.assigned_agent,
        root_cause=req.root_cause,
        resolution_notes=req.resolution_notes,
    )
    if not t:
        raise HTTPException(status_code=404, detail=f"Ticket {ticket_id} not found")

    audit_repo.log(
        actor=req.assigned_agent or "system",
        role="DEVOPS_ENGINEER",
        action="ticket:update",
        resource=ticket_id,
        status="ALLOWED",
        details={"new_status": req.status}
    )
    return t
