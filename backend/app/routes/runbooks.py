"""app/routes/runbooks.py — DevOps runbook catalog, execution runner, and Two-Man approvals."""

from __future__ import annotations
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field

from ..database.runbook_repository import RunbookRepository
from ..database.audit_repository import AuditRepository
from ..devops.runner import RunbookRunner
from ..security.approval_gate import check_approval_requirement
from ..security.rbac import authorize_action

router = APIRouter(prefix="/api/v1/runbooks", tags=["runbooks"])


class RunbookExecuteRequest(BaseModel):
    triggered_by: str = Field(..., description="Caller identity e.g. devops-lead@corp")
    caller_role: str = "DEVOPS_ENGINEER"
    ticket_id: Optional[str] = None
    parameters: Dict[str, Any] = Field(default_factory=dict)


class ApprovalResolveRequest(BaseModel):
    decision: str = Field(..., description="'APPROVED' or 'REJECTED'")
    approver: str = Field(..., description="Approver identity")
    approver_role: str = "SRE_LEAD"
    reason: str = ""


def get_runbook_repo(request: Request) -> RunbookRepository:
    return request.app.state.runbook_repo


def get_audit_repo(request: Request) -> AuditRepository:
    return request.app.state.audit_repo


@router.get("")
def list_runbooks(
    category: Optional[str] = Query(None),
    runbook_repo: RunbookRepository = Depends(get_runbook_repo)
):
    return runbook_repo.list_runbooks(category=category)


@router.get("/{runbook_id}")
def get_runbook(runbook_id: str, runbook_repo: RunbookRepository = Depends(get_runbook_repo)):
    rb = runbook_repo.get_runbook(runbook_id)
    if not rb:
        raise HTTPException(status_code=404, detail=f"Runbook {runbook_id} not found")
    return rb


@router.post("/{runbook_id}/execute")
def execute_runbook(
    runbook_id: str,
    req: RunbookExecuteRequest,
    runbook_repo: RunbookRepository = Depends(get_runbook_repo),
    audit_repo: AuditRepository = Depends(get_audit_repo)
):
    rb = runbook_repo.get_runbook(runbook_id)
    if not rb:
        raise HTTPException(status_code=404, detail=f"Runbook {runbook_id} not found")

    # 1. Two-Man Rule Check
    needs_approval, approval_reason = check_approval_requirement(rb["risk_level"], req.triggered_by)
    if rb["requires_approval"]:
        needs_approval = True

    execution = runbook_repo.create_execution(
        runbook_id=runbook_id,
        triggered_by=req.triggered_by,
        parameters=req.parameters,
        ticket_id=req.ticket_id,
        requires_approval=needs_approval,
    )

    audit_repo.log(
        actor=req.triggered_by,
        role=req.caller_role,
        action="runbook:execute",
        resource=runbook_id,
        status="PENDING_APPROVAL" if needs_approval else "EXECUTED",
        details={"execution_id": execution["execution_id"], "risk_level": rb["risk_level"], "needs_approval": needs_approval}
    )

    # 2. If approved/safe, execute immediately
    if not needs_approval:
        run_res = RunbookRunner.execute_steps(rb["execution_steps"], req.parameters)
        execution = runbook_repo.update_execution(
            execution_id=execution["execution_id"],
            status="COMPLETED" if run_res["success"] else "FAILED",
            append_logs=run_res["logs"],
        )

    res = dict(execution)
    res["needs_approval"] = needs_approval
    res["approval_reason"] = approval_reason if needs_approval else None
    return res


@router.get("/executions/{execution_id}")
def get_execution(execution_id: str, runbook_repo: RunbookRepository = Depends(get_runbook_repo)):
    ex = runbook_repo.get_execution(execution_id)
    if not ex:
        raise HTTPException(status_code=404, detail=f"Execution {execution_id} not found")
    return ex


@router.get("/approvals/pending")
def list_pending_approvals(runbook_repo: RunbookRepository = Depends(get_runbook_repo)):
    return runbook_repo.list_pending_approvals()


@router.post("/approvals/{approval_id}/resolve")
def resolve_approval(
    approval_id: str,
    req: ApprovalResolveRequest,
    runbook_repo: RunbookRepository = Depends(get_runbook_repo),
    audit_repo: AuditRepository = Depends(get_audit_repo)
):
    # Verify approver holds SRE_LEAD or ADMIN role
    if not authorize_action(req.approver_role, "approval:grant"):
        raise HTTPException(status_code=403, detail="Approver lacks permission 'approval:grant'. Must be SRE_LEAD or ADMIN.")

    appr = runbook_repo.resolve_approval(
        approval_id=approval_id,
        decision=req.decision,
        approver=req.approver,
        reason=req.reason,
    )
    if not appr:
        raise HTTPException(status_code=404, detail=f"Approval {approval_id} not found")

    # If approved, run the pending execution
    if req.decision == "APPROVED":
        ex = runbook_repo.get_execution(appr["execution_id"])
        if ex:
            rb = runbook_repo.get_runbook(ex["runbook_id"])
            if rb:
                run_res = RunbookRunner.execute_steps(rb["execution_steps"], ex["parameters"])
                runbook_repo.update_execution(
                    execution_id=ex["execution_id"],
                    status="COMPLETED" if run_res["success"] else "FAILED",
                    append_logs=run_res["logs"],
                    approved_by=req.approver,
                )

    audit_repo.log(
        actor=req.approver,
        role=req.approver_role,
        action="approval:resolve",
        resource=approval_id,
        status="ALLOWED",
        details={"decision": req.decision, "reason": req.reason}
    )

    return appr
