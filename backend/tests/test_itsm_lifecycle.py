"""backend/tests/test_itsm_lifecycle.py — ITSM ticket lifecycle & on-call triage tests."""

from __future__ import annotations
from datetime import datetime, timezone


def test_create_ticket_p1_critical_triggers_oncall_page(client):
    r = client.post("/api/v1/tickets", json={
        "title": "Production Database Down - All payment transactions failing",
        "description": "Postgres connection pool exhausted; users receiving HTTP 500 error across checkout.",
        "requester": "sre-engineer@corp.internal",
        "department": "Platform SRE",
    })
    assert r.status_code == 200
    data = r.json()
    assert data["ticket_id"].startswith("INC-")
    assert data["priority"] == "P1_CRITICAL"
    assert data["assigned_team"] == "SRE_ONCALL"
    assert "oncall_escalation" in data
    assert data["oncall_escalation"]["status"] == "ACKNOWLEDGED"
    assert "#war-room-" in data["oncall_escalation"]["slack_channel"]


def test_create_ticket_p2_high(client):
    r = client.post("/api/v1/tickets", json={
        "title": "High API Latency on Ingress Gateway",
        "description": "504 Gateway Timeouts observed on 8% of requests to search service.",
        "requester": "devops-eng@corp.internal",
        "department": "Infrastructure",
    })
    assert r.status_code == 200
    data = r.json()
    assert data["priority"] == "P2_HIGH"
    assert data["assigned_team"] == "DEVOPS_CORE"


def test_create_ticket_p4_low(client):
    r = client.post("/api/v1/tickets", json={
        "title": "Access request for Grafana dashboard",
        "description": "How to request read-only viewer access for new hire onboarding?",
        "requester": "newhire@corp.internal",
        "department": "Analytics",
    })
    assert r.status_code == 200
    data = r.json()
    assert data["priority"] == "P4_LOW"
    assert data["assigned_team"] == "IT_HELPDESK"


def test_update_ticket_status_in_progress_and_resolve(client):
    create = client.post("/api/v1/tickets", json={
        "title": "VPN connection dropping repeatedly",
        "description": "WireGuard client throws handshake timeout after 10 minutes.",
        "requester": "emp-101@corp.internal",
    })
    tid = create.json()["ticket_id"]

    # Move to IN_PROGRESS
    up1 = client.patch(f"/api/v1/tickets/{tid}", json={
        "status": "IN_PROGRESS",
        "assigned_agent": "it-support-sarah@corp.internal"
    })
    assert up1.status_code == 200
    assert up1.json()["status"] == "IN_PROGRESS"
    assert up1.json()["assigned_agent"] == "it-support-sarah@corp.internal"

    # Resolve ticket
    up2 = client.patch(f"/api/v1/tickets/{tid}", json={
        "status": "RESOLVED",
        "root_cause": "Expired WireGuard certificate profile",
        "resolution_notes": "Regenerated profile and tested connection successfully."
    })
    assert up2.status_code == 200
    assert up2.json()["status"] == "RESOLVED"
    assert up2.json()["resolved_at"] is not None


def test_list_tickets_filtered_by_priority(client):
    r = client.get("/api/v1/tickets", params={"priority": "P1_CRITICAL"})
    assert r.status_code == 200
    for t in r.json():
        assert t["priority"] == "P1_CRITICAL"


def test_get_ticket_not_found_404(client):
    r = client.get("/api/v1/tickets/INC-NONEXISTENT")
    assert r.status_code == 404
