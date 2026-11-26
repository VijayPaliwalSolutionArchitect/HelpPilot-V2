"""app/database/ticket_repository.py — Repository pattern for ITSM Incident & Service Tickets."""

from __future__ import annotations
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from .connection import Database


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class TicketRepository:
    """Manages persistence, queries, and state transitions for ITSM tickets."""

    def __init__(self, db: Database):
        self.db = db

    def create_ticket(
        self,
        title: str,
        description: str,
        requester: str,
        department: str,
        category: str = "infrastructure",
        priority: str = "P3_MEDIUM",
        assigned_team: str = "IT_HELPDESK"
    ) -> Dict[str, Any]:
        tid = f"INC-{uuid.uuid4().hex[:6].upper()}"
        now = _utc_now_iso()

        # Calculate SLA deadline based on ITIL priority
        sla_hours = 0.25 if priority == "P1_CRITICAL" else 1 if priority == "P2_HIGH" else 4 if priority == "P3_MEDIUM" else 24
        deadline = (datetime.now(timezone.utc) + timedelta(hours=sla_hours)).isoformat()

        with self.db.conn:
            self.db.conn.execute(
                """INSERT INTO tickets 
                   (ticket_id, title, description, requester, department, category, priority, status, assigned_team, sla_deadline, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (tid, title, description, requester, department, category, priority, "OPEN", assigned_team, deadline, now, now)
            )

        return self.get_ticket(tid)

    def get_ticket(self, ticket_id: str) -> Optional[Dict[str, Any]]:
        cur = self.db.conn.cursor()
        cur.execute("SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,))
        row = cur.fetchone()
        return dict(row) if row else None

    def list_tickets(self, status: Optional[str] = None, priority: Optional[str] = None) -> List[Dict[str, Any]]:
        cur = self.db.conn.cursor()
        query = "SELECT * FROM tickets WHERE 1=1"
        params = []
        if status:
            query += " AND status = ?"
            params.append(status)
        if priority:
            query += " AND priority = ?"
            params.append(priority)
        query += " ORDER BY created_at DESC"
        cur.execute(query, params)
        return [dict(r) for r in cur.fetchall()]

    def update_ticket_status(
        self,
        ticket_id: str,
        status: str,
        assigned_agent: Optional[str] = None,
        root_cause: Optional[str] = None,
        resolution_notes: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        now = _utc_now_iso()
        resolved_at = now if status in ("RESOLVED", "CLOSED") else None

        with self.db.conn:
            self.db.conn.execute(
                """UPDATE tickets 
                   SET status = ?, assigned_agent = COALESCE(?, assigned_agent), root_cause = COALESCE(?, root_cause),
                       resolution_notes = COALESCE(?, resolution_notes), updated_at = ?, resolved_at = COALESCE(?, resolved_at)
                   WHERE ticket_id = ?""",
                (status, assigned_agent, root_cause, resolution_notes, now, resolved_at, ticket_id)
            )
        return self.get_ticket(ticket_id)

    def get_ticket_metrics(self) -> Dict[str, Any]:
        cur = self.db.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM tickets")
        total = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM tickets WHERE status NOT IN ('RESOLVED', 'CLOSED')")
        active = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM tickets WHERE priority = 'P1_CRITICAL' AND status NOT IN ('RESOLVED', 'CLOSED')")
        p1_active = cur.fetchone()[0]

        cur.execute("SELECT priority, COUNT(*) FROM tickets GROUP BY priority")
        by_priority = {r[0]: r[1] for r in cur.fetchall()}

        return {
            "total_tickets": total,
            "active_incidents": active,
            "critical_p1_count": p1_active,
            "by_priority": by_priority
        }
