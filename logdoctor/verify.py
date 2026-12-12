"""Verify: re-check after a fix and report whether it worked."""

from __future__ import annotations

import subprocess
from typing import Any


def verify(rule: dict[str, Any]) -> bool:
    """Run the rule's verify check and return True if it passes."""
    check = rule.get("verify")
    if not check:
        return False
    try:
        result = subprocess.run(
            check.split(), capture_output=True, text=True, timeout=15
        )
        return result.returncode == 0
    except Exception:  # noqa: BLE001
        return False
