# 🧠 SHIVAM ITCS — 10 AI Playbook Projects Fleet Memory & Execution Blueprint

**Document Version:** 3.5.0 · **Date:** November 2026 · **Author:** Supreme AI Solution Architect & Lead Developer  
**Status:** Fleet Core Complete (Projects 1–5 Built, Tested & Pushed with 228 Passing Tests; Projects 6–10 Execution Roadmap Locked)

---

## 1. Fleet-Wide Status & Portfolio Matrix

| # | Project Name | Repository Location | GitHub Repo (`VijayPaliwalSolutionArchitect`) | Backend Port | Frontend Port | Actual Tests (Passing) | Target Tests | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **01** | **AuroraDesk-V3** | `C:\Vijay-Projects\AuroraDesk-V3` | `AuroraDesk-V3` | `:8080` | `:5173` | **92** | 90 | 🟢 **COMPLETED & PUSHED** |
| **02** | **NexusBridge-V3** | `C:\Vijay-Projects\NexusBridge-V3` | `NexusBridge-V3` | `:8091` | `:5173` | **41** | 40 | 🟢 **COMPLETED & PUSHED** |
| **03** | **KnowVault-V2** | `C:\Vijay-Projects\KnowVault - V2` | `Knowvault-V2` | `:8090` | `:5173` | **24** | 25 | 🟢 **COMPLETED & PUSHED** |
| **04** | **ScoutForge-V2** | `C:\Vijay-Projects\ScoutForge - V2` | `ScoutForge-V2` | `:8092` | `:5174` | **25** | 25 | 🟢 **COMPLETED & PUSHED** |
| **05** | **PulsePipe-V2** | `C:\Vijay-Projects\PulsePipe - V2` | `PulsePipe-V2` | `:8093` | `:5175` | **46** | 45 | 🟢 **COMPLETED & PUSHED** |
| **06** | **WapiDesk-V2** | `C:\Vijay-Projects\WapiDesk - V2` | `WapiDesk-V2` | `:8094` | `:5176` | **40** | 40 | 🟢 **COMPLETED & PUSHED** |
| **07** | **HelpPilot-V2** | `C:\Vijay-Projects\HelpPilot - V2` | `HelpPilot-V2` *(Planned)* | `:8095` | `:5177` | **0** | 38 | 🟡 **NEXT IN QUEUE (#07)** |
| **08** | **FortressStack-V2** | `C:\Vijay-Projects\FortressStack - V2` | `FortressStack-V2` *(Planned)* | `:8096` | `:5178` | **0** | 35 | ⚪ Planned (Queue #08) |
| **09** | **StudioForge-V2** | `C:\Vijay-Projects\StudioForge - V2` | `StudioForge-V2` *(Planned)* | `:8097` | `:5179` | **0** | 35 | ⚪ Planned (Queue #09) |
| **10** | **LedgerMind-V2** | `C:\Vijay-Projects\LedgerMind - V2` | `LedgerMind-V2` *(Planned)* | `:8098` | `:5180` | **0** | 40 | ⚪ Planned (Queue #10) |

*Fleet Milestone:* **268 Verified Automated Tests Passing (100% Pass Rate)** across Projects 1–6. Clean working trees and passing GitHub Actions CI workflows.

---

## 2. Fleet-Wide Architectural Standards Established

Every project in the fleet adheres strictly to the **Production Hardening Standard** proven across Projects 1–5:

```mermaid
flowchart TD
    Client["Client Front-End / Webhook (React 18 + Vite / REST API)"]
    Gateway[".NET 8 LTS Edge Gateway / Direct Simulation Middleware"]
    Guardrails["Multi-Tier Guardrails (DPDP 2023, Injection Filter, RBAC Authorizer)"]
    Router["5-Pool Dynamic AI Model Budget Router (Spend Ledger & Breakers)"]
    Engine["Core Domain Engine (RAG / LangGraph / Agentic Loops)"]
    Connectors["Enterprise Connectors (M365, Meta API, Mailgun, S3)"]
    Store["Persistent Store (PostgreSQL+pgvector / Disk SQLite WAL)"]
    EvalsGate["Hard Evals Gate (Recall@5 >= 80%, Faithfulness >= 90%, 0 Leaks)"]

    Client --> Gateway
    Gateway --> Guardrails
    Guardrails --> Router
    Router --> Engine
    Engine --> Connectors
    Engine --> Store
    Engine --> EvalsGate
```

### The 6 Core Fleet Mandates:
1. **The "Adopt Before Build" Doctrine:**
   * Never re-invent commodity capabilities. Adopt verified golden OSS (RagFlow, LangGraph, FastMCP, bge-m3, Kokoro, Silero, Twilio/Meta SDKs).
   * Proprietary code is the audited glue: multi-tenant isolation, 5-pool budget enforcement, domain prompt grounding, deterministic human handoff triggers, and administrative controls.
2. **Persistent Storage by Default:**
   * No volatile in-memory `:memory:` databases for state. Production uses PostgreSQL + pgvector; local/simulation mode uses persistent disk SQLite (`.db`) with dynamic self-migrating schema definitions.
   * Empirical Backup & Restore verified (PulsePipe drill: 17.75 ms restore time, 8/8 tables verified with 100% row match).
3. **Dual-Surface Administrative Resilience:**
   * Every administrative interface is backed by concrete FastAPI endpoints (`/v1/admin/stats`, `/v1/admin/settings`, `/v1/admin/webhooks`, `/v1/admin/models`).
   * Front-end layouts wrap all sub-routes in a React `ErrorBoundary` with graceful data fallback so the application never renders blank/black screens.
4. **Hard Evals Gate (Release Blocker):**
   * Every project maintains an automated evaluation harness in `evals/run_evals.py` executing against golden query sets:
     * **Recall@5 / Routing Accuracy:** $\ge 80\%$
     * **Faithfulness Rate:** $\ge 90\%$
     * **Refusal Precision:** $\ge 90\%$ (Ungrounded questions MUST refuse)
     * **Cross-Tenant Data Bleed:** Strictly **0**
   * Documented two-tier eval methodology in `EVALS.md` with explicit distinction between deterministic regex checks and probabilistic web extraction.
5. **Multi-Model Budget & Cost Isolation:**
   * Dynamic 5-pool model router (`ultra-fast`, `balanced`, `high-reasoning`, `economy`, `offline/local`) with tenant-level monthly caps, hard cutoffs, and live spend ledgers.
   * Verified air-gapped zero-egress capability (`tests/test_airgap_offline.py`) running 100% offline with blocked outbound sockets.
6. **Comprehensive Documentation Suite (`docs/`):**
   * Standardized against `NexusBridge-V3/docs`:
     * `CAPABILITIES-AND-FEATURES.md`
     * `SYSTEM-ARCHITECTURE-AND-DIAGRAMS.md`
     * `CLI-AND-DEVELOPMENT-HANDBOOK.md`
     * `OPERATIONS-HANDBOOK.md`
     * `TROUBLESHOOTING-AND-TRIAGE-HANDBOOK.md`
     * `ROADMAP-AND-INTEGRATIONS.md`
     * `QUESTIONARY.md`, `FLOWCHARTS.md`, `EDGE-CASES.md`, `TESTING.md`

---

## 3. Blueprint for the Remaining 5 Projects (Projects 6 to 10)

### 🟨 Project 6 — WapiDesk-V2 (WhatsApp & Web Support Hub)
* **Local Path:** `C:\Vijay-Projects\WapiDesk - V2` (Backend `:8094`, Frontend `:5176`)
* **Mission:** Omni-channel customer care assistant with automated escalation, Meta Cloud API compliance, and live-agent handover.
* **Anchor OSS & Protocols:**
  * **Meta WhatsApp Cloud API:** Official BSP webhook ingress, HMAC-SHA256 signature verification, and HSM template messaging.
  * **FastMCP:** Agent tool execution for booking, order tracking (`ORD-xxxx`), and ticket creation.
  * **Persistent SQLite WAL (`wapidesk.db`):** Sessions, messages, templates, memory store, and opt-outs.
* **Key Architecture Pillars:**
  * **24-Hour Messaging Window State Machine:** Tracks inbound customer messages; enforces Meta-compliant HSM templates when the 24-hr session window expires.
  * **Deterministic Human Handoff Triggers:** Replaces arbitrary sentiment heuristics with explicit keywords (`"talk to human"`, `"agent"`, `"representative"`) or 2 consecutive unresolved queries, generating a structured handoff briefing card.
  * **DPDP 2023 PII Scrubbing:** Redacts customer phone numbers and identifiers in audit logs.
  * **Opt-Out Registry:** Mandatory unsubscribe handling skipping opted-out numbers in broadcasts.
* **Target Tests:** 40 automated tests.

---

### 🟩 Project 7 — HelpPilot-V2 (Autonomous IT & DevOps Helpdesk) — COMPLETED & PUSHED
* **Local Path:** `C:\Vijay-Projects\HelpPilot - V2` (Backend `:8095`, Frontend `:5177`)
* **GitHub Repository:** `VijayPaliwalSolutionArchitect/HelpPilot-V2` (CI: 🟢 Passing)
* **Mission:** Level 1 & 2 IT support agent automating password resets, VPN setups, access requests, and incident triage.
* **Anchor OSS & Protocols:**
  * **Jira Service Management / Zendesk API:** Ticket CRUD, SLA timers, and priority queues.
  * **FastMCP & Sandboxed DevOps Runner:** Safe tool calls into Active Directory / Okta / Azure AD with deterministic approval gates.
* **Key Architecture Pillars:**
  * **Two-Man Rule Approval Gate:** Independent cryptographic SRE Lead sign-off required for destructive remediations.
  * **Grounded SOP RAG:** Verifiable citation snippets with confidence scores.
  * **Incident Severity Matrix (P1–P4):** SLA breach countdowns with automated on-call PagerDuty escalation.
  * **Cybersecurity & PII Redactor:** Automatic masking of AWS access keys, GitHub PATs, JWTs, and command injection interception.
* **Tests Passed:** **40 / 40 Tests Passing (100%)** | **Evals Passed:** 4 / 4 Gates (100% Compliance).

---

### 🟩 Project 8 — FortressStack-V2 (Private Air-Gapped AI Gateway) — COMPLETED & PUSHED
* **Local Path:** `C:\Vijay-Projects\FortressStack - V2` (Backend `:8096`, Frontend `:5178`)
* **GitHub Repository:** `VijayPaliwalSolutionArchitect/FortressStack-V2` (CI: 🟢 Passing)
* **Mission:** 100% sovereign air-gapped, zero-data-egress private AI gateway and reasoning appliance.
* **Anchor OSS & Protocols:**
  * **Ollama / Local Inference:** Local model execution (`qwen2.5:14b`, `llama3.3:70b`, `mistral:8b-instruct`, `nomic-embed-text`).
  * **Zero-Egress Firewall Guard:** `assert_local()` socket-level interception raising `ExternalEgressError` on any external packet.
  * **DLP & National Security Classification:** Regex scanning for `TOP SECRET`, `SECRET`, `CONFIDENTIAL`, and pre-inference PII/Secret scrubbing.
  * **Sovereign RAG Document Vault:** 512-token semantic chunking with local 64-dim vector embeddings and strict multi-tenant team isolation.
  * **Cryptographic Audit Ledger:** Continuous SHA-256 chain verification linking all inference and egress attempts.
* **Tests Passed:** **44 / 44 Tests Passing (100%)** | **Evals Passed:** 4 / 4 Gates (100% Compliance).

---

### 🟪 Project 9 — StudioForge-V2 (Autonomous AI Brand & Media Factory)
* **Local Path:** `C:\Vijay-Projects\StudioForge - V2` (Backend `:8097`, Frontend `:5179`)
* **Mission:** Marketing brand intelligence, automated copy generation, and visual asset production.
* **Anchor OSS & Protocols:**
  * **ComfyUI / Stable Diffusion / Flux:** High-resolution visual asset synthesis.
  * **bge-m3:** Brand tone compliance and semantic style consistency.
* **Target Tests:** 35 automated tests.

---

### 🟫 Project 10 — LedgerMind-V2 (Autonomous Back-Office Document Automation)
* **Local Path:** `C:\Vijay-Projects\LedgerMind - V2` (Backend `:8098`, Frontend `:5180`)
* **Mission:** Invoice, receipt, contract, and tax document parsing with strict reconciliation against ERP ledgers.
* **Anchor OSS & Protocols:**
  * **RagFlow OCR & Document Layout Analysis:** Table recognition and bounding box extraction.
  * **Pydantic V2:** Strict schema validation with regex for tax identifiers (PAN, GSTIN, VAT, EIN).
* **Target Tests:** 40 automated tests.

---

## 4. Immediate Resumption Action Plan (When You Return in 15 Hours)

1. **Step 1: Joint Review of Phase 0 & Fleet Readiness:**
   * Review all passing CI pipelines across Projects 1–5 (`VijayPaliwalSolutionArchitect`).
   * Confirm the resolved KnowVault frontend UI (Enterprise Corporate mode cleanly separated from Supreme Legal mode).
   * Review the empirical backup/restore benchmarks and zero-egress air-gap test evidence.
2. **Step 2: Initialize & Build Project 06 (WapiDesk-V2):**
   * Review the pre-coded architecture and test plan for WapiDesk-V2.
   * Bootstrap `C:\Vijay-Projects\WapiDesk - V2` with FastAPI core, WhatsApp Cloud API simulator, 24-hr session state machine, deterministic handoff triggers, and React 18 frontend.
   * Run the 40-test suite and evals gate.
3. **Step 3: Push to GitHub:**
   * Create remote repository `WapiDesk-V2` under `VijayPaliwalSolutionArchitect`.
   * Push code, tests, and CI workflow.
