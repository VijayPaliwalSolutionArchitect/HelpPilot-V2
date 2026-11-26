"""app/security/pii_redactor.py — Redaction of cloud credentials, tokens, and PII."""

from __future__ import annotations
import re

AWS_KEY_REGEX = re.compile(r"\bAKIA[0-9A-Z]{16}\b")
GH_PAT_REGEX = re.compile(r"\b(?:ghp_[0-9a-zA-Z]{20,}|github_pat_[0-9a-zA-Z_]{20,})\b")
JWT_REGEX = re.compile(r"\bBearer\s+[A-Za-z0-9\-_=]+\.[A-Za-z0-9\-_=]+\.?[A-Za-z0-9\-_.+/=]*\b", re.IGNORECASE)
DB_CONN_REGEX = re.compile(r"(postgres(?:ql)?|mysql|mongodb)://[^:]+:([^@]+)@", re.IGNORECASE)
PHONE_REGEX = re.compile(r"(?:\+91[\-\s]?|91[\-\s]?|0)?[6-9]\d{9}\b")
PAN_REGEX = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b", re.IGNORECASE)
AADHAAR_REGEX = re.compile(r"\b\d{4}\s\d{4}\s\d{4}\b|\b[2-9]\d{3}\d{4}\d{4}\b")


def redact_sensitive_data(text: str) -> str:
    """Masks secret cloud credentials, API tokens, connection passwords, and PII."""
    out = AWS_KEY_REGEX.sub("[REDACTED_AWS_KEY]", text)
    out = GH_PAT_REGEX.sub("[REDACTED_GITHUB_PAT]", out)
    out = JWT_REGEX.sub("[REDACTED_BEARER_TOKEN]", out)
    out = DB_CONN_REGEX.sub(r"\1://[USER]:[REDACTED_DB_PASSWORD]@", out)
    out = PAN_REGEX.sub("[REDACTED_PAN]", out)
    out = PHONE_REGEX.sub("[REDACTED_PHONE]", out)
    out = AADHAAR_REGEX.sub("[REDACTED_AADHAAR]", out)
    return out
