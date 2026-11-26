# 🚨 HelpPilot V2 — Autonomous Internal ITSM & DevOps SRE Helpdesk

[![CI](https://github.com/VijayPaliwalSolutionArchitect/HelpPilot-V2/actions/workflows/ci.yml/badge.svg)](https://github.com/VijayPaliwalSolutionArchitect/HelpPilot-V2/actions/workflows/ci.yml)
[![Tests: 40 Passed](https://img.shields.io/badge/tests-40%20passed-brightgreen.svg)](#)
[![Evals: 4/4 Gates 100%](https://img.shields.io/badge/evals-4%2F4%20passed-brightgreen.svg)](#)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](#)
[![React 18](https://img.shields.io/badge/react-18.3-61dafb.svg)](#)
[![Two-Man Rule](https://img.shields.io/badge/Security-Two--Man%20Rule%20Enforced-red.svg)](#)

> **Enterprise Autonomous ITSM & DevOps Platform:** An intelligent internal support desk and SRE orchestrator featuring ITIL P1–P4 severity triage with automated PagerDuty paging, sandboxed DevOps runbook executions guarded by cryptographic Two-Man Rule approvals, verifiable SOP RAG retrieval, and 5-pool dynamic model budget routing.

---

## 🌟 Key Capabilities

* **ITIL Incident Lifecycle Management:** Automated P1–P4 severity triage with countdown SLA timers (P1=15m, P2=1h, P3=4h, P4=24h) and automated on-call PagerDuty escalation.
* **Cryptographic Two-Man Rule Approval Gate:** High-risk or destructive remediations (e.g., node drain, database connection termination, production restarts) cannot execute without independent cryptographic sign-off from an SRE Lead.
* **Sandboxed DevOps Runbook Runner:** Deterministic runbook execution catalog with structured parameter passing, process isolation, stdout/stderr capture, and timeout safeguards.
* **Grounded SOP Knowledge Retrieval (RAG):** Context-aware SOP retrieval with verifiable provenance citations (source document, section header, and snippet confidence scoring).
* **Cybersecurity & Prompt Hardening:** Real-time sanitization of secrets (AWS access keys, GitHub PATs, JWT tokens, DB passwords) and adversarial prompt injection / bash pipe interception.
* **Role-Based Access Control (RBAC):** Strict operational boundaries for `EMPLOYEE`, `DEVOPS_ENGINEER`, `SRE_LEAD`, and `ADMIN`.
* **5-Pool AI Model Budget Router:** Intelligently allocates calls across Fast, Balanced, High-Reasoning, Creative, and Local-Offline tiers with an immutable budget ledger.

---

## 🚀 Quick Start

### 1. Backend Service (Port :8095)
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --port 8095 --reload
```

### 2. Frontend Workstation (Port :5177)
```bash
cd frontend
npm install
npm run dev
```

### 3. Run Automated 40-Test Suite & Hard Evals Gate
```bash
cd backend
python -m pytest tests/ -v
python ../evals/run_evals.py
```

---

## 🏗️ Architecture & Separation of Concerns

HelpPilot V2 follows a strict separation of concerns:
```
HelpPilot - V2/
├── backend/
│   ├── app/
│   │   ├── config/          # Pydantic typed settings & SLA constants
│   │   ├── database/        # Relational schema & typed repositories
│   │   ├── ingestion/       # SOP chunking & vector indexing
│   │   ├── rag/             # Grounded retrieval & citation formatting
│   │   ├── itsm/            # ITIL severity engine & on-call pager
│   │   ├── devops/          # Sandboxed runbook runner & K8s diagnostics
│   │   ├── security/        # RBAC, Two-Man Rule, PII & injection filters
│   │   ├── llm/             # 5-pool model budget router & offline fallback
│   │   ├── routes/          # Clean FastAPI endpoints
│   │   └── main.py          # Application lifespan & CORS
│   └── tests/               # 40 comprehensive pytest unit & integration tests
├── evals/                   # Automated 4-gate release benchmark
├── frontend/                # React 18 Glassmorphic Workstation
└── docs/                    # Technical architecture & operational specs
```
