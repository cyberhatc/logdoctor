"""Tests for the rule engine."""

from logdoctor.collectors import LogData
from logdoctor.rule_engine import Match, Rule, RuleEngine


def make_rule(rule_id: str, symptom: str, match: str) -> Rule:
    return Rule(
        id=rule_id,
        symptom=symptom,
        check="true",
        match=match,
        cause="test cause",
        fix={"command": "true", "risk": "low", "undo": "false", "verify": "true"},
        confidence="high",
    )


def test_match_pattern_found() -> None:
    rule = make_rule("r1", "wifi", "Soft blocked: yes")
    data = LogData(journal="wlan0: Soft blocked: yes")
    assert rule.matches(data) is True


def test_match_pattern_not_found() -> None:
    rule = make_rule("r1", "wifi", "Soft blocked: yes")
    data = LogData(journal="everything is fine")
    assert rule.matches(data) is False


def test_engine_filters_by_symptom() -> None:
    engine = RuleEngine.__new__(RuleEngine)
    engine.rules = [
        make_rule("w1", "wifi", "Soft blocked: yes"),
        make_rule("s1", "sound", "\[off\]"),
    ]
    data = LogData(journal="Soft blocked: yes")
    matches = engine.match(data, "wifi")
    assert len(matches) == 1
    assert matches[0].rule.id == "w1"


def test_safety_allowlist() -> None:
    from logdoctor.safety import is_allowed

    assert is_allowed("rfkill unblock wifi") is True
    assert is_allowed("rfkill block wifi") is True
    assert is_allowed("rm -rf /") is False
    assert is_allowed("systemctl start NetworkManager") is True


def test_verify_passes() -> None:
    from logdoctor.verify import verify

    assert verify({"verify": "true"}) is True
    assert verify({"verify": "false"}) is False
