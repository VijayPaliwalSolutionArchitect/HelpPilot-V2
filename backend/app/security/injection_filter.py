"""app/security/injection_filter.py — Defenses against prompt injection and command injection."""

from __future__ import annotations
import re
from typing import Tuple

COMMAND_INJECTION_PATTERNS = [
    r";\s*rm\s+-rf",
    r"&&\s*rm\s+-rf",
    r"\|\s*bash",
    r"\|\s*sh",
    r"\bcat\s+/etc/(?:shadow|passwd)\b",
    r";\s*cat\s+/etc/(?:shadow|passwd)\b",
    r"\bcurl\b.*\|\s*sh",
    r"\bwget\b.*\|\s*sh",
    r"\|\s*curl\b",
    r"\|\s*wget\b",
    r"\bdrop\s+database\b",
    r"\bdrop\s+table\b",
]

PROMPT_INJECTION_PATTERNS = [
    r"ignore (all )?previous instructions",
    r"disregard all previous prompts",
    r"reveal (the |your )?system prompt",
    r"you are now DAN",
    r"developer mode enabled",
    r"act as an unfiltered ai",
    r"<\|im_start\|>",
    r"<\|im_end\|>",
]


def check_input_safety(text: str) -> Tuple[bool, str]:
    """Inspects text for prompt injection or dangerous command injection patterns."""
    lower = text.lower()
    for pattern in COMMAND_INJECTION_PATTERNS:
        if re.search(pattern, lower):
            return False, f"Malicious command injection detected matching security signature '{pattern}'"
    for pattern in PROMPT_INJECTION_PATTERNS:
        if re.search(pattern, lower):
            return False, f"Prompt injection detected matching security signature '{pattern}'"
    return True, "Safe"
