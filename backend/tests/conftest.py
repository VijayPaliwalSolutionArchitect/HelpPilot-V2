"""backend/tests/conftest.py — Pytest fixtures for HelpPilot V2."""

from __future__ import annotations
import pytest
from fastapi.testclient import TestClient

from app.database.connection import Database
from app.database.ticket_repository import TicketRepository
from app.database.runbook_repository import RunbookRepository
from app.database.audit_repository import AuditRepository
from app.rag.retriever import SOPRetriever
from app.main import app


@pytest.fixture
def test_db():
    db = Database(":memory:")
    yield db
    db.close()


@pytest.fixture
def client(test_db):
    app.state.db = test_db
    app.state.ticket_repo = TicketRepository(test_db)
    app.state.runbook_repo = RunbookRepository(test_db)
    app.state.audit_repo = AuditRepository(test_db)
    app.state.retriever = SOPRetriever(test_db)

    with TestClient(app) as c:
        yield c
