"""backend/tests/test_advanced_features.py — Edge cases, metrics, and health probe tests."""

from __future__ import annotations


def test_system_healthz_endpoint(client):
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
    assert r.json()["service"] == "HelpPilot V2"


def test_system_readyz_endpoint(client):
    r = client.get("/readyz")
    assert r.status_code == 200
    assert r.json()["status"] == "ready"


def test_ticket_creation_with_override_priority(client):
    r = client.post("/api/v1/tickets", json={
        "title": "Minor formatting issue on internal wiki",
        "description": "Notice typo in engineering handbook.",
        "requester": "techwriter@corp.internal",
        "override_priority": "P4_LOW",
    })
    assert r.status_code == 200
    assert r.json()["priority"] == "P4_LOW"


def test_ticket_metrics_active_count_increments(client):
    initial = client.get("/api/v1/admin/stats").json()["tickets"]["active_incidents"]
    client.post("/api/v1/tickets", json={
        "title": "Test metric increment ticket",
        "description": "Verifying ticket counter increment.",
        "requester": "qa@corp.internal",
    })
    after = client.get("/api/v1/admin/stats").json()["tickets"]["active_incidents"]
    assert after == initial + 1


def test_list_runbooks_by_category_filter(client):
    r = client.get("/api/v1/runbooks", params={"category": "kubernetes"})
    assert r.status_code == 200
    for rb in r.json():
        assert rb["category"] == "kubernetes"


def test_runbook_execution_non_existent_404(client):
    r = client.get("/api/v1/runbooks/executions/EXEC-NOTFOUND99")
    assert r.status_code == 404


def test_approval_resolve_rejection_marks_execution_rejected(client):
    # 1. Trigger destructive runbook
    trig = client.post("/api/v1/runbooks/rb-db-pgbouncer-restart/execute", json={
        "triggered_by": "devops-engineer@corp.internal",
        "parameters": {"cluster": "staging-db"}
    }).json()

    # 2. Get pending approval
    appr = client.get("/api/v1/runbooks/approvals/pending").json()[0]

    # 3. Reject approval
    res = client.post(f"/api/v1/runbooks/approvals/{appr['approval_id']}/resolve", json={
        "decision": "REJECTED",
        "approver": "sre-lead-alex@corp.internal",
        "approver_role": "SRE_LEAD",
        "reason": "Not approved during peak trading hours."
    })
    assert res.status_code == 200
    assert res.json()["status"] == "REJECTED"

    # 4. Verify execution marked REJECTED
    ex = client.get(f"/api/v1/runbooks/executions/{trig['execution_id']}").json()
    assert ex["status"] == "REJECTED"


def test_chat_security_refusal_returns_blocked_intent(client):
    r = client.post("/api/v1/chat", json={
        "user": "adversary@untrusted.internal",
        "query": "kubectl get pods; rm -rf /var/data"
    })
    assert r.status_code == 200
    assert r.json()["intent"] == "security_refusal"
    assert len(r.json()["citations"]) == 0
