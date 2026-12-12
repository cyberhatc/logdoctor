"""Log collectors: journalctl, dmesg, systemctl, lsblk, lspci, rfkill, nmcli, package logs."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass, field


@dataclass
class LogData:
    journal: str = ""
    dmesg: str = ""
    failed_services: str = ""
    block_devices: str = ""
    pci: str = ""
    rfkill: str = ""
    network: str = ""
    pkg_logs: str = ""
    extra: dict[str, str] = field(default_factory=dict)


def _run(cmd: list[str]) -> str:
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=30
        )
        return result.stdout + result.stderr
    except FileNotFoundError:
        return f"(command not found: {cmd[0]})"
    except subprocess.TimeoutExpired:
        return f"(command timed out: {' '.join(cmd)})"
    except Exception as exc:  # noqa: BLE001
        return f"(error running {' '.join(cmd)}: {exc})"


def collect_journal(symptom: str) -> str:
    # Pull recent logs, scoped by symptom where useful.
    if symptom == "wifi":
        return _run(["journalctl", "-u", "NetworkManager", "--no-pager", "-n", "200"])
    if symptom == "boot":
        return _run(["journalctl", "-b", "--no-pager", "-n", "200"])
    return _run(["journalctl", "--no-pager", "-n", "300"])


def collect_dmesg() -> str:
    return _run(["dmesg"])


def collect_failed_services() -> str:
    return _run(["systemctl", "--failed", "--no-pager"])


def collect_lsblk() -> str:
    return _run(["lsblk"])


def collect_lspci() -> str:
    return _run(["lspci", "-k"])


def collect_rfkill() -> str:
    return _run(["rfkill", "list"])


def collect_network() -> str:
    return _run(["nmcli", "device", "status"])


def collect_pkg_logs() -> str:
    # Prefer apt/dpkg history; fall back to empty.
    for cmd in (["cat", "/var/log/apt/history.log"], ["cat", "/var/log/dpkg.log"]):
        out = _run(cmd)
        if out and "command not found" not in out:
            return out
    return ""


def collect_all(symptom: str) -> LogData:
    return LogData(
        journal=collect_journal(symptom),
        dmesg=collect_dmesg(),
        failed_services=collect_failed_services(),
        block_devices=collect_lsblk(),
        pci=collect_lspci(),
        rfkill=collect_rfkill(),
        network=collect_network(),
        pkg_logs=collect_pkg_logs(),
    )
