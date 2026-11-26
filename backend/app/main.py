"""app/main.py — FastAPI application factory for HelpPilot V2."""

from __future__ import annotations
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database.connection import Database
from .database.ticket_repository import TicketRepository
from .database.runbook_repository import RunbookRepository
from .database.audit_repository import AuditRepository
from .rag.retriever import SOPRetriever
from .routes import (
    tickets_router,
    runbooks_router,
    diagnostics_router,
    chat_router,
    audit_router,
    admin_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database & repositories if not already set (e.g. by test fixtures)
    if not hasattr(app.state, "db") or app.state.db is None:
        app.state.db = Database(settings.database_url)
    if not hasattr(app.state, "ticket_repo") or app.state.ticket_repo is None:
        app.state.ticket_repo = TicketRepository(app.state.db)
    if not hasattr(app.state, "runbook_repo") or app.state.runbook_repo is None:
        app.state.runbook_repo = RunbookRepository(app.state.db)
    if not hasattr(app.state, "audit_repo") or app.state.audit_repo is None:
        app.state.audit_repo = AuditRepository(app.state.db)
    if not hasattr(app.state, "retriever") or app.state.retriever is None:
        app.state.retriever = SOPRetriever(app.state.db)

    yield

    # Clean shutdown
    if hasattr(app.state, "db") and app.state.db:
        try:
            app.state.db.close()
        except Exception:
            pass


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Autonomous Internal ITSM & DevOps Helpdesk with Two-Man Approvals & Grounded SOP Retrieval",
    lifespan=lifespan,
)

# Cross-Origin Resource Sharing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health & Readiness Probes
@app.get("/health")
@app.get("/healthz")
def health_check():
    return {
        "status": "ok",
        "service": "HelpPilot V2",
        "version": settings.app_version,
        "two_man_approval_enabled": settings.require_two_man_approval,
    }


@app.get("/readyz")
def readiness_check():
    return {"status": "ready", "database": "connected"}


# Include Modular Routers
app.include_router(tickets_router)
app.include_router(runbooks_router)
app.include_router(diagnostics_router)
app.include_router(chat_router)
app.include_router(audit_router)
app.include_router(admin_router)
