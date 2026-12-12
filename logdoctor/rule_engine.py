"""Rule engine: match known faults by pattern plus confirming checks."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class Rule:
    id: str
    symptom: str
    check: str
    match: str
    cause: str
    fix: dict[str, Any]
    confidence: str = "medium"
    evidence_lines: list[str] = field(default_factory=list)

    def matches(self, data: object) -> bool:
        """Return True if the match pattern appears in the relevant log text."""
        if hasattr(data, "__dataclass_fields__"):
            values = [getattr(data, f) for f in data.__dataclass_fields__]  # type: ignore[attr-defined]
        elif isinstance(data, dict):
            values = list(data.values())
        else:
            values = [data]
        haystack = "\n".join(str(v) for v in values if isinstance(v, str))
        return re.search(self.match, haystack, re.IGNORECASE) is not None

    def confirm(self) -> bool:
        """Run the confirming check command; True if it succeeds."""
        try:
            result = subprocess.run(
                self.check.split(), capture_output=True, text=True, timeout=15
            )
            return result.returncode == 0
        except Exception:  # noqa: BLE001
            return False


@dataclass
class Match:
    rule: Rule
    confidence: str
    evidence: list[str]


class RuleEngine:
    def __init__(self, rules_dir: str | Path | None = None) -> None:
        self.rules: list[Rule] = []
        self.rules_dir = Path(rules_dir) if rules_dir else Path(__file__).parent / "rules"
        self._load_rules()

    def _load_rules(self) -> None:
        if not self.rules_dir.exists():
            return
        for path in sorted(self.rules_dir.glob("*.yaml")):
            with path.open() as fh:
                raw = yaml.safe_load(fh)
            rule = Rule(
                id=raw["id"],
                symptom=raw["symptom"],
                check=raw["check"],
                match=raw["match"],
                cause=raw["cause"],
                fix=raw["fix"],
                confidence=raw.get("confidence", "medium"),
            )
            self.rules.append(rule)

    def match(self, data: object, symptom: str) -> list[Match]:
        matches: list[Match] = []
        for rule in self.rules:
            if rule.symptom not in (symptom, "all"):
                continue
            if not rule.matches(data):
                continue
            if not rule.confirm():
                # Pattern matched but confirming check failed — lower confidence.
                confidence = "low"
            else:
                confidence = rule.confidence
            matches.append(
                Match(
                    rule=rule,
                    confidence=confidence,
                    evidence=self._extract_evidence(data, rule.match),
                )
            )
        return matches

    @staticmethod
    def _extract_evidence(data: object, pattern: str) -> list[str]:
        if hasattr(data, "__dataclass_fields__"):
            values = [getattr(data, f) for f in data.__dataclass_fields__]  # type: ignore[attr-defined]
        elif isinstance(data, dict):
            values = list(data.values())
        else:
            values = [data]
        lines: list[str] = []
        rx = re.compile(pattern, re.IGNORECASE)
        for value in values:
            if not isinstance(value, str):
                continue
            for line in value.splitlines():
                if rx.search(line):
                    lines.append(line.strip())
                    if len(lines) >= 5:
                        return lines
        return lines
