"""app/security/rbac.py — Deterministic Role-Based Access Control matrix."""

from __future__ import annotations
from typing import Dict, List, Set

ROLES = {
    "EMPLOYEE": {
        "description": "Standard company employee; can submit tickets, view own history, search SOPs.",
        "permissions": {"ticket:create", "ticket:view_own", "sop:read", "chat:ask"}
    },
    "DEVOPS_ENGINEER": {
        "description": "Core DevOps engineer; can view all tickets, execute safe/medium runbooks, inspect k8s.",
        "permissions": {"ticket:create", "ticket:view_all", "ticket:update", "sop:read", "chat:ask", "runbook:execute_safe", "k8s:inspect"}
    },
    "SRE_LEAD": {
        "description": "Senior SRE / Incident Commander; can approve destructive runbooks and resolve P1 war rooms.",
        "permissions": {"ticket:create", "ticket:view_all", "ticket:update", "ticket:resolve_p1", "sop:read", "chat:ask", "runbook:execute_safe", "runbook:execute_destructive", "approval:grant", "k8s:inspect", "k8s:mutate"}
    },
    "ADMIN": {
        "description": "Platform administrator; unrestricted fleet configuration and audit inspection.",
        "permissions": {"*"}
    }
}


def authorize_action(role: str, permission: str) -> bool:
    """Verifies whether role holds the specified permission."""
    role_def = ROLES.get(role.upper())
    if not role_def:
        return False
    perms: Set[str] = role_def["permissions"]
    return "*" in perms or permission in perms
