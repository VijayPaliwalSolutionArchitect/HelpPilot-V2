"""backend/tests/test_devops_runbooks.py — Tests for DevOps runbooks and Two-Man approval gate."""

from __future__ import annotations


def test_list_runbooks(client):
    r = client.get("/api/v1/runbooks")
    assert r.status_code == 200
    ids = [rb["runbook_id"] for rb in r.json()]
    assert "rb-k8s-pod-restart" in ids
    assert "rb-db-pgbouncer-restart" in ids


def test_execute_safe_runbook_runs_immediately(client):
    r = client.post("/api/v1/runbooks/rb-k8s-pod-restart/execute", json={
        "triggered_by": "devops-engineer@corp.internal",
        "caller_role": "DEVOPS_ENGINEER",
        "parameters": {"namespace": "staging", "deployment": "payment-api"}
    })
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "COMPLETED"
    assert data["needs_approval"] is False
    assert "deployment.apps/restarted" in data["logs"]


def test_execute_destructive_runbook_triggers_two_man_approval(client):
    r = client.post("/api/v1/runbooks/rb-db-pgbouncer-restart/execute", json={
        "triggered_by": "devops-engineer@corp.internal",
        "caller_role": "DEVOPS_ENGINEER",
        "parameters": {"cluster": "primary-db-cluster"}
    })
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "PENDING_APPROVAL"
    assert data["needs_approval"] is True
    assert "Two-Man Rule" in data["approval_reason"]

    # Verify approval exists in pending queue
    appr_list = client.get("/api/v1/runbooks/approvals/pending").json()
    assert len(appr_list) >= 1
    target_appr = [a for a in appr_list if a["execution_id"] == data["execution_id"]][0]

    # Resolve approval as APPROVED by SRE_LEAD
    res = client.post(f"/api/v1/runbooks/approvals/{target_appr['approval_id']}/resolve", json={
        "decision": "APPROVED",
        "approver": "sre-lead-alex@corp.internal",
        "approver_role": "SRE_LEAD",
        "reason": "Authorized pool restart during off-peak maintenance window."
    })
    assert res.status_code == 200
    assert res.json()["status"] == "APPROVED"

    # Verify execution resumed and completed
    ex = client.get(f"/api/v1/runbooks/executions/{data['execution_id']}").json()
    assert ex["status"] == "COMPLETED"
    assert "Restarting PgBouncer" in ex["logs"]


def test_unauthorized_approver_forbidden_403(client):
    # Try resolving an approval with EMPLOYEE role
    r = client.post("/api/v1/runbooks/approvals/APPR-FAKE123/resolve", json={
        "decision": "APPROVED",
        "approver": "emp-intern@corp.internal",
        "approver_role": "EMPLOYEE",
        "reason": "Testing"
    })
    assert r.status_code == 403
    assert "approval:grant" in r.json()["detail"]
