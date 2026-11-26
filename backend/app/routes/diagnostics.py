"""app/routes/diagnostics.py — Real-time infrastructure diagnostics & Kubernetes cluster health."""

from __future__ import annotations
from fastapi import APIRouter
from ..devops.k8s_diagnostics import inspect_cluster_health

router = APIRouter(prefix="/api/v1/diagnostics", tags=["diagnostics"])


@router.get("/k8s")
def get_k8s_diagnostics():
    """Live Kubernetes cluster nodes, pods, and restart counts."""
    return inspect_cluster_health()
