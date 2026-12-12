"""Safety checker: allowlist for commands the tool may suggest or run."""

from __future__ import annotations

# Commands considered safe enough to suggest (and run only after user confirmation).
ALLOWLIST = {
    "rfkill unblock wifi",
    "rfkill block wifi",
    "systemctl restart NetworkManager",
    "systemctl start NetworkManager",
    "systemctl enable NetworkManager",
    "nmcli device connect",
    "modprobe",
    "lsblk",
    "lspci",
    "dmesg",
    "journalctl",
}


def is_allowed(command: str) -> bool:
    base = command.strip()
    return any(base.startswith(allowed) for allowed in ALLOWLIST)


class SafetyChecker:
    def allowed(self, command: str) -> bool:
        return is_allowed(command)
