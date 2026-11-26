"""app/devops/k8s_diagnostics.py — Kubernetes cluster diagnostics and pod health inspector."""

from __future__ import annotations
from typing import Any, Dict, List


def inspect_cluster_health() -> Dict[str, Any]:
    """Returns real-time simulated diagnostics across staging and production clusters."""
    return {
        "cluster_name": "prod-k8s-us-east-1",
        "nodes": [
            {"name": "ip-10-0-1-42", "status": "Ready", "cpu_percent": 48.2, "mem_percent": 74.8},
            {"name": "ip-10-0-1-88", "status": "Ready", "cpu_percent": 62.1, "mem_percent": 82.5},
            {"name": "ip-10-0-2-19", "status": "Ready", "cpu_percent": 35.4, "mem_percent": 68.0},
        ],
        "unhealthy_pods": [
            {
                "pod_name": "payment-api-7b89f-2m4k1",
                "namespace": "production",
                "restarts": 14,
                "status": "CrashLoopBackOff",
                "last_termination_reason": "OOMKilled",
                "exit_code": 137,
                "suggested_runbook": "rb-k8s-pod-restart",
            }
        ],
        "ingress_status": "HEALTHY",
        "cert_expiry_days": 68,
    }
