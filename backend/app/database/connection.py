"""app/database/connection.py — Database connection manager with WAL mode and initial seed fixtures."""

from __future__ import annotations
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from .schema import SCHEMA_DDL

INITIAL_SOPS = [
    {
        "doc_id": "sop-k8s-oom",
        "title": "Kubernetes Pod OOMKilled & CrashLoopBackOff Troubleshooting",
        "category": "kubernetes",
        "tags": ["k8s", "oom", "crashloop", "memory"],
        "body": """## Incident Resolution: Pod CrashLoopBackOff / OOMKilled (Exit Code 137)
1. Run `kubectl describe pod <pod-name> -n <namespace>` and inspect `Last State: Terminated` with `Reason: OOMKilled`.
2. Inspect JVM / Container memory limit in Helm values or deployment manifest.
3. Check memory metrics in Prometheus: `container_memory_working_set_bytes`.
4. If memory leak suspected, dump heap before restart: `kubectl exec -it <pod-name> -- jcmd 1 GC.heap_dump /tmp/heap.hprof`.
5. Safe automated remediation: Execute runbook `k8s-pod-restart` (medium risk).
6. Long-term fix: Increase container limit by 25% and create Jira ticket for memory leak investigation."""
    },
    {
        "doc_id": "sop-vpn-reset",
        "title": "Corporate WireGuard / OpenVPN Authentication Reset",
        "category": "identity",
        "tags": ["vpn", "okta", "access", "network"],
        "body": """## Standard Operating Procedure: Corporate VPN Access Troubleshooting
1. Verify user status in Okta Directory: Ensure account is ACTIVE and belongs to `group-engineers-global`.
2. Check MFA status: Verify whether user's Duo or Okta Verify token is in locked/stale state.
3. If user receives `TLS Handshake Failed`, revoke stale WireGuard certificate and regenerate client profile.
4. Safe automated remediation: Execute runbook `identity-mfa-token-reset` (safe risk).
5. Ensure split-tunnel routing allows CIDR `10.240.0.0/16` for internal staging clusters."""
    },
    {
        "doc_id": "sop-postgres-pool",
        "title": "PostgreSQL Connection Pool Exhaustion (FATAL: remaining connection slots reserved)",
        "category": "database",
        "tags": ["postgres", "pgbouncer", "database", "connections"],
        "body": """## Incident Resolution: PostgreSQL Remaining Connection Slots Exhausted
1. Run `SELECT count(*), state FROM pg_stat_activity GROUP BY state;` to check idle connections in transaction.
2. Check PgBouncer pool saturation on port 6432: `SHOW POOLS;`.
3. Terminate runaway idle connections: `SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE state = 'idle in transaction' AND state_change < now() - INTERVAL '15 minutes';`.
4. Remediation runbook: Execute `db-pgbouncer-restart` (high risk, requires SRE approval)."""
    },
    {
        "doc_id": "sop-disk-cleanup",
        "title": "EC2 / Node Root Disk Exhaustion (>90% Disk Full)",
        "category": "aws",
        "tags": ["disk", "storage", "aws", "docker"],
        "body": """## Standard Operating Procedure: Server Disk Space Emergency Cleanup
1. SSH to instance and identify large directories: `df -h` and `du -sh /* 2>/dev/null | sort -hr | head -n 10`.
2. Clean stale Docker / containerd build layers: `docker system prune -af --volumes`.
3. Rotate and truncate runaway journald logs: `journalctl --vacuum-time=2d`.
4. Automated remediation: Execute runbook `aws-ec2-disk-cleanup` (medium risk, automated safe execution)."""
    }
]

INITIAL_RUNBOOKS = [
    {
        "runbook_id": "rb-k8s-pod-restart",
        "name": "Kubernetes Rolling Pod Restart",
        "category": "kubernetes",
        "risk_level": "MEDIUM_MUTATING",
        "description": "Performs zero-downtime rolling restart of deployment pods in staging or production.",
        "parameters_schema": json.dumps({
            "namespace": {"type": "string", "default": "production"},
            "deployment": {"type": "string", "required": True}
        }),
        "execution_steps": json.dumps([
            "kubectl rollout restart deployment/{deployment} -n {namespace}",
            "kubectl rollout status deployment/{deployment} -n {namespace} --timeout=120s"
        ]),
        "requires_approval": 0
    },
    {
        "runbook_id": "rb-db-pgbouncer-restart",
        "name": "Restart PgBouncer Connection Pooler",
        "category": "database",
        "risk_level": "HIGH_DESTRUCTIVE",
        "description": "Restarts PgBouncer connection pooler during severe connection leakage. High risk: requires SRE Lead approval.",
        "parameters_schema": json.dumps({
            "cluster": {"type": "string", "default": "primary-db-cluster"}
        }),
        "execution_steps": json.dumps([
            "systemctl restart pgbouncer",
            "pg_isready -h localhost -p 6432"
        ]),
        "requires_approval": 1
    },
    {
        "runbook_id": "rb-identity-mfa-reset",
        "name": "Reset Employee Okta/VPN MFA Token",
        "category": "identity",
        "risk_level": "SAFE_READONLY",
        "description": "Resets temporary session lock on Okta MFA and re-issues an authentication challenge.",
        "parameters_schema": json.dumps({
            "user_email": {"type": "string", "required": True}
        }),
        "execution_steps": json.dumps([
            "okta-cli user mfa reset --email {user_email}",
            "okta-cli user notify-sms --email {user_email}"
        ]),
        "requires_approval": 0
    },
    {
        "runbook_id": "rb-aws-disk-cleanup",
        "name": "Emergency Disk Prune (Docker & Journald)",
        "category": "aws",
        "risk_level": "MEDIUM_MUTATING",
        "description": "Executes Docker image prune and journalctl vacuum to recover disk capacity on alerting instances.",
        "parameters_schema": json.dumps({
            "instance_id": {"type": "string", "required": True}
        }),
        "execution_steps": json.dumps([
            "docker system prune -f",
            "journalctl --vacuum-time=1d"
        ]),
        "requires_approval": 0
    }
]


class Database:
    """Enterprise SQLite database manager supporting ACID transactions and WAL mode."""

    def __init__(self, database_url: str):
        self.database_url = database_url
        if database_url != ":memory:":
            Path(database_url).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.database_url, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._setup_pragmas()
        self._init_schema()
        self._seed_data()

    def _setup_pragmas(self):
        """Enforces WAL mode, foreign keys, and synchronous NORMAL for high throughput."""
        with self.conn:
            self.conn.execute("PRAGMA foreign_keys = ON;")
            if self.database_url != ":memory:":
                self.conn.execute("PRAGMA journal_mode = WAL;")
                self.conn.execute("PRAGMA synchronous = NORMAL;")

    def _init_schema(self):
        with self.conn:
            self.conn.executescript(SCHEMA_DDL)

    def _seed_data(self):
        now = datetime.now(timezone.utc).isoformat()
        with self.conn:
            cur = self.conn.cursor()
            cur.execute("SELECT COUNT(*) FROM sop_documents")
            if cur.fetchone()[0] == 0:
                for sop in INITIAL_SOPS:
                    cur.execute(
                        "INSERT INTO sop_documents (doc_id, title, category, tags, body, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
                        (sop["doc_id"], sop["title"], sop["category"], json.dumps(sop["tags"]), sop["body"], now)
                    )
            cur.execute("SELECT COUNT(*) FROM runbooks")
            if cur.fetchone()[0] == 0:
                for rb in INITIAL_RUNBOOKS:
                    cur.execute(
                        "INSERT INTO runbooks (runbook_id, name, category, risk_level, description, parameters_schema, execution_steps, requires_approval, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (rb["runbook_id"], rb["name"], rb["category"], rb["risk_level"], rb["description"], rb["parameters_schema"], rb["execution_steps"], rb["requires_approval"], now)
                    )

    def backup_to_file(self, target_path: str):
        target_conn = sqlite3.connect(target_path)
        with target_conn:
            self.conn.backup(target_conn)
        target_conn.close()

    def integrity_check(self) -> str:
        cur = self.conn.cursor()
        cur.execute("PRAGMA integrity_check;")
        return cur.fetchone()[0]

    def close(self):
        if self.conn:
            self.conn.close()
