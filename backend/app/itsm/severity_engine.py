"""app/itsm/severity_engine.py — ITIL Incident severity classifier & team router."""

from __future__ import annotations
import re
from typing import Tuple

P1_TRIGGERS = [
    r"\boutage\b", r"\bdown\b", r"\bcrashed\b", r"\bdata loss\b", r"\bdatabase is down\b",
    r"\ball users\b", r"\bproduction down\b", r"\bsev-?1\b", r"\bp1\b", r"\bpayment gateway failing\b"
]

P2_TRIGGERS = [
    r"\blatency\b", r"\bhigh error rate\b", r"\b504 gateway\b", r"\bthrottling\b",
    r"\bdegraded\b", r"\bcluster memory\b", r"\bpartial outage\b", r"\bp2\b", r"\bsev-?2\b"
]

P4_TRIGGERS = [
    r"\bhow to\b", r"\bdocumentation\b", r"\baccess request\b", r"\bnew employee\b",
    r"\bonboarding\b", r"\bquestion\b", r"\bp4\b", r"\bsev-?4\b"
]


def classify_incident(text: str) -> Tuple[str, str, float]:
    """Classifies text into (priority, assigned_team, confidence).
    
    Priority levels:
      - P1_CRITICAL -> SRE_ONCALL (15-min SLA)
      - P2_HIGH     -> DEVOPS_CORE (1-hour SLA)
      - P3_MEDIUM   -> IT_HELPDESK (4-hour SLA)
      - P4_LOW      -> IT_HELPDESK (24-hour SLA)
    """
    lower = text.lower()

    for pattern in P1_TRIGGERS:
        if re.search(pattern, lower):
            return "P1_CRITICAL", "SRE_ONCALL", 0.98

    for pattern in P2_TRIGGERS:
        if re.search(pattern, lower):
            return "P2_HIGH", "DEVOPS_CORE", 0.90

    for pattern in P4_TRIGGERS:
        if re.search(pattern, lower):
            return "P4_LOW", "IT_HELPDESK", 0.85

    # Default to P3 Standard
    return "P3_MEDIUM", "IT_HELPDESK", 0.80
