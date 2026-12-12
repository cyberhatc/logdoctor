"""LLM adapter: Ollama / llama.cpp fallback for unknown faults.

The model never executes anything. Output must follow a fixed JSON schema:

    {
      "cause": "human-readable cause",
      "confidence": "low|medium|high",
      "evidence": ["quoted log line 1", "quoted log line 2"],
      "fix": {
        "command": "safe command to run (or null)",
        "risk": "low|medium|high",
        "undo": "how to reverse it",
        "verify": "command to confirm it worked"
      }
    }

Returns None when no local model is available — the tool stays useful offline.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

DEFAULT_BASE_URL = "http://localhost:11434"
DEFAULT_MODEL = "qwen2.5-coder:1.5b"
SYSTEM_PROMPT = """You are LogDoctor, a Linux diagnostic assistant. You only explain faults and suggest fixes; you never execute commands.

Given system logs and a symptom, reply with ONLY a JSON object (no markdown, no extra text) with these exact keys:
- cause: string, short human-readable cause
- confidence: "low" | "medium" | "high"
- evidence: array of strings, exact log lines that prove the cause
- fix: object with command (string or null), risk ("low"|"medium"|"high"), undo (string), verify (string)

If you cannot determine the cause, set cause to "unknown", command to null, and risk to "low".
Never suggest destructive commands (rm, dd, mkfs, format, :(){ :|:& };:).
"""


def _post_json(base_url: str, model: str, prompt: str, timeout: float = 60.0) -> str | None:
    url = base_url.rstrip("/") + "/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "system": SYSTEM_PROMPT,
        "stream": False,
        "format": "json",
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8")
    except (urllib.error.URLError, OSError, TimeoutError):
        return None
    try:
        return json.loads(body).get("response", "")
    except (json.JSONDecodeError, AttributeError):
        return None


def explain_unknown(
    log_text: str,
    symptom: str,
    base_url: str = DEFAULT_BASE_URL,
    model: str = DEFAULT_MODEL,
) -> dict[str, Any] | None:
    """Ask a local model to explain an unknown fault.

    Returns a parsed dict matching the schema above, or None if no model is
    reachable or it returns unusable output.
    """
    truncated = log_text[-4000:]  # keep prompt small
    prompt = (
        f"Symptom: {symptom}\n\n"
        f"Logs (most recent first):\n{truncated}\n\n"
        "Reply with only the JSON object."
    )
    raw = _post_json(base_url, model, prompt)
    if not raw:
        return None
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        # Try to salvage a JSON object embedded in the text.
        start = raw.find("{")
        end = raw.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                parsed = json.loads(raw[start : end + 1])
            except json.JSONDecodeError:
                return None
        else:
            return None

    # Normalise shape.
    parsed.setdefault("cause", "unknown")
    parsed.setdefault("confidence", "low")
    parsed.setdefault("evidence", [])
    fix = parsed.get("fix")
    if not isinstance(fix, dict):
        fix = {}
        parsed["fix"] = fix
    fix.setdefault("command", None)
    fix.setdefault("risk", "low")
    fix.setdefault("undo", "N/A")
    fix.setdefault("verify", "N/A")
    return parsed
