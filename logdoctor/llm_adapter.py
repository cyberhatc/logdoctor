"""LLM adapter: Ollama / llama.cpp fallback for unknown faults.

Output must follow a fixed JSON schema. The model never executes anything.
"""

from __future__ import annotations

import json
from typing import Any

import httpx  # optional; installed with typer[all]? keep light -> use urllib


def explain_unknown(log_text: str) -> dict[str, Any] | None:
    """Ask a local model to explain an unknown fault.

    Returns a dict with cause/fix/risk/undo/evidence, or None if no model available.
    """
    # TODO: implement Ollama client once httpx/urllib wiring is wanted.
    # Keep the tool useful with NO model: return None and let the CLI say so.
    return None
