"""app/security/approval_gate.py — Two-Man Rule enforcement for destructive operations."""

from __future__ import annotations
from typing import Tuple


def check_approval_requirement(risk_level: str, actor: str) -> Tuple[bool, str]:
    """Determines if an action requires an independent secondary approver (Two-Man Rule).
    
    Rule:
      - SAFE_READONLY: Can execute immediately.
      - MEDIUM_MUTATING: Can execute immediately for DevOps/SRE, requires approval for others.
      - HIGH_DESTRUCTIVE: Strictly requires independent SRE_LEAD or ADMIN approval regardless of caller.
    """
    if risk_level == "HIGH_DESTRUCTIVE":
        return True, "High destructive risk requires explicit Two-Man Rule approval from SRE Lead or Admin."
    if risk_level == "MEDIUM_MUTATING" and actor.startswith("emp-"):
        return True, "Mutating operational actions initiated by non-engineering employees require DevOps approval."
    return False, "Auto-approved for execution."
