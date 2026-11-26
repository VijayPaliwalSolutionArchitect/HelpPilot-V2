"""backend/tests/test_rbac_approval_gates.py — Tests for deterministic RBAC matrix."""

from __future__ import annotations
from app.security.rbac import authorize_action


def test_employee_rbac_permissions():
    assert authorize_action("EMPLOYEE", "ticket:create") is True
    assert authorize_action("EMPLOYEE", "sop:read") is True
    assert authorize_action("EMPLOYEE", "runbook:execute_safe") is False
    assert authorize_action("EMPLOYEE", "runbook:execute_destructive") is False
    assert authorize_action("EMPLOYEE", "approval:grant") is False


def test_devops_engineer_rbac_permissions():
    assert authorize_action("DEVOPS_ENGINEER", "ticket:create") is True
    assert authorize_action("DEVOPS_ENGINEER", "runbook:execute_safe") is True
    assert authorize_action("DEVOPS_ENGINEER", "k8s:inspect") is True
    assert authorize_action("DEVOPS_ENGINEER", "approval:grant") is False


def test_sre_lead_rbac_permissions():
    assert authorize_action("SRE_LEAD", "approval:grant") is True
    assert authorize_action("SRE_LEAD", "runbook:execute_destructive") is True
    assert authorize_action("SRE_LEAD", "k8s:mutate") is True


def test_admin_unrestricted_permissions():
    assert authorize_action("ADMIN", "arbitrary:system:action") is True
    assert authorize_action("ADMIN", "approval:grant") is True
