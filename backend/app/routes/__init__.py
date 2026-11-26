"""API Routes package for HelpPilot V2."""

from .tickets import router as tickets_router
from .runbooks import router as runbooks_router
from .diagnostics import router as diagnostics_router
from .chat import router as chat_router
from .audit import router as audit_router
from .admin import router as admin_router

__all__ = [
    "tickets_router",
    "runbooks_router",
    "diagnostics_router",
    "chat_router",
    "audit_router",
    "admin_router",
]
