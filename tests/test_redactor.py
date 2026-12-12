"""Tests for the redactor."""

from logdoctor.redactor import redact_text


def test_redacts_ip_addresses() -> None:
    assert "[IP]" in redact_text("connected to 192.168.1.5")


def test_redacts_mac_addresses() -> None:
    assert "[MAC]" in redact_text("lladdr 00:11:22:33:44:55")


def test_redacts_tokens() -> None:
    assert "[TOKEN]" in redact_text("token abcdefghijklmnopqrstuvwxyz1234567890ab")
