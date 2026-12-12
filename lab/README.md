# LogDoctor broken-Linux lab

VM scripts that deliberately cause each fault so you can test detection,
fix, and verify end-to-end. Run these inside a disposable VM — **not on your
daily-driver machine**.

| Script | Fault | Undo |
|---|---|---|
| `break-wifi-rfkill.sh` | Soft-blocks Wi-Fi | `rfkill unblock wifi` |
| `break-sound-mute.sh` | Mutes Master audio | `amixer set Master unmute` |
| `break-disk-full.sh` | Fills root disk | delete the fill file |
| `break-failing-service.sh` | Creates a failed systemd service | `systemctl disable --now logdoctor-test-fail` |

Usage:
```bash
sudo bash lab/break-wifi-rfkill.sh
logdoctor wifi        # should detect and offer rfkill unblock wifi
sudo bash lab/break-wifi-rfkill.sh undo   # restore
```
