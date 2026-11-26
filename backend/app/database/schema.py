"""app/database/schema.py — Relational DDL definitions for HelpPilot V2."""

SCHEMA_DDL = """
-- 1. ITSM Incident & Service Tickets
CREATE TABLE IF NOT EXISTS tickets (
    ticket_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    requester TEXT NOT NULL,
    department TEXT NOT NULL,
    category TEXT NOT NULL,          -- 'infrastructure', 'access_request', 'hardware', 'software', 'network'
    priority TEXT NOT NULL,          -- 'P1_CRITICAL', 'P2_HIGH', 'P3_MEDIUM', 'P4_LOW'
    status TEXT NOT NULL,            -- 'OPEN', 'IN_PROGRESS', 'PENDING_APPROVAL', 'RESOLVED', 'CLOSED'
    assigned_team TEXT NOT NULL,     -- 'SRE_ONCALL', 'DEVOPS_CORE', 'IT_HELPDESK', 'SECURITY'
    assigned_agent TEXT,
    root_cause TEXT,
    resolution_notes TEXT,
    sla_deadline TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    resolved_at TEXT
);

-- 2. DevOps Runbook Catalog
CREATE TABLE IF NOT EXISTS runbooks (
    runbook_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,          -- 'kubernetes', 'aws', 'database', 'identity'
    risk_level TEXT NOT NULL,        -- 'SAFE_READONLY', 'MEDIUM_MUTATING', 'HIGH_DESTRUCTIVE'
    description TEXT NOT NULL,
    parameters_schema TEXT NOT NULL, -- JSON Schema of required parameters
    execution_steps TEXT NOT NULL,   -- JSON array of executable action steps
    requires_approval INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

-- 3. Runbook Execution History
CREATE TABLE IF NOT EXISTS executions (
    execution_id TEXT PRIMARY KEY,
    runbook_id TEXT NOT NULL,
    ticket_id TEXT,
    triggered_by TEXT NOT NULL,      -- User or Agent ID
    status TEXT NOT NULL,            -- 'PENDING_APPROVAL', 'RUNNING', 'COMPLETED', 'FAILED', 'REJECTED'
    approved_by TEXT,
    parameters TEXT NOT NULL,        -- JSON parameters passed
    logs TEXT NOT NULL,              -- Execution log stream
    started_at TEXT NOT NULL,
    finished_at TEXT,
    FOREIGN KEY (runbook_id) REFERENCES runbooks (runbook_id)
);

-- 4. Two-Man Rule Approval Queue
CREATE TABLE IF NOT EXISTS approvals (
    approval_id TEXT PRIMARY KEY,
    execution_id TEXT NOT NULL,
    action_name TEXT NOT NULL,
    risk_level TEXT NOT NULL,
    requested_by TEXT NOT NULL,
    status TEXT NOT NULL,            -- 'PENDING', 'APPROVED', 'REJECTED'
    approver TEXT,
    reason TEXT,
    created_at TEXT NOT NULL,
    resolved_at TEXT,
    FOREIGN KEY (execution_id) REFERENCES executions (execution_id)
);

-- 5. Engineering Runbooks & SOP Knowledge Base
CREATE TABLE IF NOT EXISTS sop_documents (
    doc_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    tags TEXT NOT NULL,              -- JSON array of tags
    body TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- 6. Immutable Compliance & RBAC Audit Trail
CREATE TABLE IF NOT EXISTS audit_logs (
    log_id TEXT PRIMARY KEY,
    actor TEXT NOT NULL,
    role TEXT NOT NULL,              -- 'EMPLOYEE', 'DEVOPS_ENGINEER', 'SRE_LEAD', 'ADMIN'
    action TEXT NOT NULL,
    resource TEXT NOT NULL,
    status TEXT NOT NULL,            -- 'ALLOWED', 'DENIED', 'EXECUTED'
    details TEXT NOT NULL,           -- JSON metadata
    timestamp TEXT NOT NULL
);

-- 7. Employee CSAT & MTTR Analytics
CREATE TABLE IF NOT EXISTS csat_surveys (
    survey_id TEXT PRIMARY KEY,
    ticket_id TEXT NOT NULL,
    rating INTEGER NOT NULL,         -- 1 to 5 stars
    feedback TEXT,
    timestamp TEXT NOT NULL,
    FOREIGN KEY (ticket_id) REFERENCES tickets (ticket_id)
);
"""
