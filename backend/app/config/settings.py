"""app/config/settings.py — System configuration for HelpPilot V2."""

from __future__ import annotations
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Enterprise runtime configuration for HelpPilot V2."""

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- Core Application Identity ---
    app_name: str = "HelpPilot V2 — Autonomous Internal ITSM & DevOps Helpdesk"
    app_version: str = "2.0.0"
    debug: bool = False
    port: int = 8095

    # --- Persistence ---
    database_url: str = str(BACKEND_DIR / "data" / "helppilot.db")

    # --- ITSM SLA Thresholds (in minutes) ---
    sla_p1_critical_minutes: int = 15      # P1 Outage: 15-min SLA
    sla_p2_high_minutes: int = 60          # P2 Degraded: 1-hour SLA
    sla_p3_medium_minutes: int = 240       # P3 Standard: 4-hour SLA
    sla_p4_low_minutes: int = 1440         # P4 Request: 24-hour SLA

    # --- Security & Governance ---
    require_two_man_approval: bool = True  # Destructive DevOps actions require explicit SRE/Admin approval
    enforce_rbac: bool = True
    dpdp_pii_redaction: bool = True

    # --- RAG Retrieval ---
    rag_max_chunks: int = 3
    rag_confidence_threshold: float = 0.50


settings = Settings()
