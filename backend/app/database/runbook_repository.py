"""app/database/runbook_repository.py — Repository pattern for DevOps runbooks and two-man approvals."""

from __future__ import annotations
import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from .connection import Database


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class RunbookRepository:
    """Manages DevOps executable runbooks, execution history, and Two-Man approvals."""

    def __init__(self, db: Database):
        self.db = db

    def list_runbooks(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        cur = self.db.conn.cursor()
        query = "SELECT * FROM runbooks"
        params = []
        if category:
            query += " WHERE category = ?"
            params.append(category)
        cur.execute(query, params)
        res = []
        for r in cur.fetchall():
            d = dict(r)
            d["parameters_schema"] = json.loads(d["parameters_schema"])
            d["execution_steps"] = json.loads(d["execution_steps"])
            res.append(d)
        return res

    def get_runbook(self, runbook_id: str) -> Optional[Dict[str, Any]]:
        cur = self.db.conn.cursor()
        cur.execute("SELECT * FROM runbooks WHERE runbook_id = ?", (runbook_id,))
        row = cur.fetchone()
        if not row:
            return None
        d = dict(row)
        d["parameters_schema"] = json.loads(d["parameters_schema"])
        d["execution_steps"] = json.loads(d["execution_steps"])
        return d

    def create_execution(
        self,
        runbook_id: str,
        triggered_by: str,
        parameters: Dict[str, Any],
        ticket_id: Optional[str] = None,
        requires_approval: bool = False
    ) -> Dict[str, Any]:
        eid = f"EXEC-{uuid.uuid4().hex[:6].upper()}"
        now = _utc_now_iso()
        status = "PENDING_APPROVAL" if requires_approval else "RUNNING"

        with self.db.conn:
            self.db.conn.execute(
                """INSERT INTO executions
                   (execution_id, runbook_id, ticket_id, triggered_by, status, parameters, logs, started_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (eid, runbook_id, ticket_id, triggered_by, status, json.dumps(parameters), f"[{now}] Execution initiated by {triggered_by}\\n", now)
            )

        if requires_approval:
            rb = self.get_runbook(runbook_id)
            aid = f"APPR-{uuid.uuid4().hex[:6].upper()}"
            with self.db.conn:
                self.db.conn.execute(
                    """INSERT INTO approvals
                       (approval_id, execution_id, action_name, risk_level, requested_by, status, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (aid, eid, rb["name"] if rb else runbook_id, rb["risk_level"] if rb else "HIGH", triggered_by, "PENDING", now)
                )

        return self.get_execution(eid)

    def get_execution(self, execution_id: str) -> Optional[Dict[str, Any]]:
        cur = self.db.conn.cursor()
        cur.execute("SELECT * FROM executions WHERE execution_id = ?", (execution_id,))
        row = cur.fetchone()
        if not row:
            return None
        d = dict(row)
        d["parameters"] = json.loads(d["parameters"])
        return d

    def update_execution(
        self,
        execution_id: str,
        status: str,
        append_logs: Optional[str] = None,
        approved_by: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        now = _utc_now_iso()
        finished_at = now if status in ("COMPLETED", "FAILED", "REJECTED") else None

        cur = self.db.conn.cursor()
        cur.execute("SELECT logs FROM executions WHERE execution_id = ?", (execution_id,))
        row = cur.fetchone()
        current_logs = row[0] if row else ""
        if append_logs:
            current_logs += f"[{now}] {append_logs}\\n"

        with self.db.conn:
            self.db.conn.execute(
                """UPDATE executions
                   SET status = ?, approved_by = COALESCE(?, approved_by), logs = ?, finished_at = COALESCE(?, finished_at)
                   WHERE execution_id = ?""",
                (status, approved_by, current_logs, finished_at, execution_id)
            )
        return self.get_execution(execution_id)

    def list_pending_approvals(self) -> List[Dict[str, Any]]:
        cur = self.db.conn.cursor()
        cur.execute("SELECT * FROM approvals WHERE status = 'PENDING' ORDER BY created_at ASC")
        return [dict(r) for r in cur.fetchall()]

    def resolve_approval(self, approval_id: str, decision: str, approver: str, reason: str = "") -> Optional[Dict[str, Any]]:
        now = _utc_now_iso()
        with self.db.conn:
            self.db.conn.execute(
                """UPDATE approvals
                   SET status = ?, approver = ?, reason = ?, resolved_at = ?
                   WHERE approval_id = ?""",
                (decision, approver, reason, now, approval_id)
            )

        cur = self.db.conn.cursor()
        cur.execute("SELECT execution_id FROM approvals WHERE approval_id = ?", (approval_id,))
        row = cur.fetchone()
        if row:
            eid = row[0]
            new_status = "RUNNING" if decision == "APPROVED" else "REJECTED"
            self.update_execution(eid, new_status, append_logs=f"Approval resolved as {decision} by {approver}. Reason: {reason}", approved_by=approver)

        cur.execute("SELECT * FROM approvals WHERE approval_id = ?", (approval_id,))
        return dict(cur.fetchone())
