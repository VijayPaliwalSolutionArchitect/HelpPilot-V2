"""app/itsm/oncall_router.py — Automated on-call pager and incident bridge creator."""

from __future__ import annotations
import uuid
from typing import Any, Dict


def trigger_oncall_page(ticket_id: str, priority: str, title: str) -> Dict[str, Any]:
    """Simulates on-call paging via PagerDuty / Opsgenie and Slack War Room creation."""
    incident_bridge_url = f"https://meet.internal.corp/incident-{ticket_id.lower()}"
    slack_channel = f"#war-room-{ticket_id.lower()}"
    paged_lead = "sre-primary-oncall@corp.internal" if priority == "P1_CRITICAL" else "devops-secondary@corp.internal"

    return {
        "page_id": f"PAGE-{uuid.uuid4().hex[:6].upper()}",
        "ticket_id": ticket_id,
        "priority": priority,
        "paged_target": paged_lead,
        "incident_bridge": incident_bridge_url,
        "slack_channel": slack_channel,
        "status": "ACKNOWLEDGED",
        "notification": f"CRITICAL INCIDENT {ticket_id} ({priority}): {title} -> Paged {paged_lead}",
    }
