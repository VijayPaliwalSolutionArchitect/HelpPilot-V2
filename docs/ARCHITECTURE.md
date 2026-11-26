# HelpPilot V2 — Technical Architecture & Operational Specification

## 1. System Overview

HelpPilot V2 provides enterprise infrastructure teams with an autonomous ITSM helpdesk and safe DevOps remediation orchestrator. It bridges the gap between conversational employee assistance and production operations while enforcing strict zero-trust safety constraints.

```
+---------------------------------------------------------------------------------------+
|                                    React 18 Frontend                                  |
|  [ Incident War Room ]    [ DevOps Runbooks ]   [ Employee Helpdesk ]   [ Audit Log ] |
+-------------------------------------------+-------------------------------------------+
                                            | JSON / REST (Port 8095)
+-------------------------------------------v-------------------------------------------+
|                                  FastAPI Gateway                                      |
|   /api/v1/tickets     /api/v1/runbooks     /api/v1/chat     /api/v1/audit     /admin  |
+---------------------+---------------------+------------------+------------------------+
                      |                     |                  |
      +---------------+-------+     +-------+--------+         |
      | ITSM & PagerDuty      |     | Grounded SOP   |         |
      | - ITIL P1-P4 Triage   |     | - Semantic RAG |         |
      | - SLA Breach Clocks   |     | - Provenance   |         |
      | - On-Call Escalation  |     | - PII Redactor |         |
      +-----------------------+     +----------------+         |
                      |                                        |
      +---------------v------------------------------+         |
      | DevOps Orchestration & Security              |         |
      | - Sandboxed Runbook Runner                   |         |
      | - Two-Man Rule Approval Gate (SRE Lead Sign) |         |
      | - RBAC Guard (Employee / DevOps / SRE / Admin|<--------+
      | - K8s Cluster Telemetry & Pod Inspection     |
      +----------------------------------------------+
                      |
      +---------------v------------------------------+
      | 5-Pool Dynamic Model Router                  |
      | Fast | Balanced | High-Reasoning | Creative  |
      | Air-Gapped Local Failover (Qwen 2.5 14B)     |
      +----------------------------------------------+
```

## 2. Security Boundaries & Two-Man Rule

Destructive infrastructure remediations (e.g. database terminations, Kubernetes pod purges, network resets) cannot be executed unilaterally by any individual.
1. A DevOps Engineer triggers execution -> System creates a cryptographic approval token.
2. The execution is placed in `PENDING_APPROVAL` status.
3. An SRE Lead or Administrator must independently review the target parameters and sign the approval.
4. All actions, approvals, and terminal outputs are committed to an immutable append-only audit trail.
