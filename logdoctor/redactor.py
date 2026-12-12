"""Redactor: strip personal data from logs before any analysis or sharing."""

from __future__ import annotations

import re

# Patterns for personal / sensitive data.
_REDACTIONS = [
    # IP addresses (IPv4)
    (re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b"), "[IP]"),
    # MAC addresses
    (re.compile(r"(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}"), "[MAC]"),
    # Usernames at start of lines / common fields (best effort)
    (re.compile(r"\b([a-z_][a-z0-9_-]{0,31})@[a-z0-9.-]+\b"), "[USER]@[HOST]"),
    # Tokens / API keys-ish strings
    (re.compile(r"\b[A-Za-z0-9_-]{32,}\b"), "[TOKEN]"),
    # Hostnames in common log contexts (very conservative)
    (re.compile(r"hostname[=:]\s*\S+", re.IGNORECASE), "hostname=[HOST]"),
]


def redact_text(text: str) -> str:
    for pattern, replacement in _REDACTIONS:
        text = pattern.sub(replacement, text)
    return text


def redact(data) -> object:
    """Redact every string field on a LogData (or any dataclass-like object)."""
    if hasattr(data, "__dataclass_fields__"):
        for field_name in data.__dataclass_fields__:  # type: ignore[attr-defined]
            value = getattr(data, field_name)
            if isinstance(value, str):
                setattr(data, field_name, redact_text(value))
            elif isinstance(value, dict):
                for k, v in value.items():
                    if isinstance(v, str):
                        value[k] = redact_text(v)
    elif isinstance(data, str):
        return redact_text(data)
    return data
