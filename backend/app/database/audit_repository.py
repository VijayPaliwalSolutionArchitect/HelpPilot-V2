"""app/database/audit_repository.py — Immutable audit logging repository for SOC2/ISO 27001 compliance."""

from __future__ import annotations
import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from .connection import Database


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class AuditRepository:
    """Records immutable audit events for every user and automated agent action."""

    def __init__(self, db: Database):
        self.db = db

    def log(
        self,
        actor: str,
        role: str,
        action: str,
        resource: str,
        status: str = "ALLOWED",
        details: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        lid = f"AUD-{uuid.uuid4().hex[:8]}"
        now = _utc_now_iso()
        details_json = json.dumps(details or {})

        with self.db.conn:
            self.db.conn.execute(
                """INSERT INTO audit_logs (log_id, actor, role, action, resource, status, details, timestamp)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (lid, actor, role, action, resource, status, details_json, now)
            )

        return {
            "log_id": lid,
            "actor": actor,
            "role": role,
            "action": action,
            "resource": resource,
            "status": status,
            "details": details or {},
            "timestamp": now,
        }

    def list_logs(self, limit: int = 50, actor: Optional[str] = None) -> List[Dict[str, Any]]:
        cur = self.db.conn.cursor()
        query = "SELECT * FROM audit_logs WHERE 1=1"
        params = []
        if actor:
            query += " AND actor = ?"
            params.append(actor)
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        cur.execute(query, params)
        res = []
        for r in cur.fetchall():
            d = dict(r)
            d["details"] = json.loads(d["details"])
            res.append(d)
        return res
