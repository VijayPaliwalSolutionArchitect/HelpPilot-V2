"""backend/tests/test_diagnostics_and_admin.py — Tests for Kubernetes diagnostics, audit logs & admin."""

from __future__ import annotations


def test_k8s_diagnostics_endpoint(client):
    r = client.get("/api/v1/diagnostics/k8s")
    assert r.status_code == 200
    data = r.json()
    assert "nodes" in data
    assert "unhealthy_pods" in data
    assert data["ingress_status"] == "HEALTHY"


def test_admin_stats_metrics(client):
    r = client.get("/api/v1/admin/stats")
    assert r.status_code == 200
    data = r.json()
    assert data["service"] == "HelpPilot V2"
    assert "tickets" in data
    assert "total_ai_spend_usd" in data
    assert "sla_thresholds" in data


def test_admin_models_overview(client):
    r = client.get("/api/v1/admin/models")
    assert r.status_code == 200
    data = r.json()
    assert "pools" in data
    assert "ultra-fast" in data["pools"]
    assert "offline" in data["pools"]


def test_audit_logs_endpoint(client):
    # Log an action via ticket creation first
    client.post("/api/v1/tickets", json={
        "title": "Audit verification ticket",
        "description": "Ensuring audit repository logs action.",
        "requester": "auditor@corp.internal",
    })

    r = client.get("/api/v1/audit/logs")
    assert r.status_code == 200
    logs = r.json()
    assert len(logs) >= 1
    assert "actor" in logs[0]
    assert "action" in logs[0]
