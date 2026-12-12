"""Safety checker: allowlist for commands the tool may suggest or run."""

from __future__ import annotations

# Commands considered safe enough to suggest (and run only after user confirmation).
# Read-only diagnostics and reversible, low-risk fixes only.
ALLOWLIST = {
    "rfkill unblock wifi",
    "rfkill block wifi",
    "systemctl restart NetworkManager",
    "systemctl start NetworkManager",
    "systemctl stop NetworkManager",
    "systemctl enable NetworkManager",
    "systemctl --failed",
    "systemctl is-active NetworkManager",
    "nmcli device connect",
    "amixer set Master unmute",
    "amixer set Master mute",
    "df -h",
    "dmesg",
    "journalctl",
    "lsblk",
    "lspci",
    "modprobe",
    "systemctl start pulseaudio",
    "systemctl stop pulseaudio",
    "systemctl restart pipewire",
    "systemctl start pipewire",
}


def is_allowed(command: str) -> bool:
    base = command.strip()
    return any(base.startswith(allowed) for allowed in ALLOWLIST)


class SafetyChecker:
    def allowed(self, command: str) -> bool:
        return is_allowed(command)
