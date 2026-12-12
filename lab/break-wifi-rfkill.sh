#!/usr/bin/env bash
# Break: soft-block Wi-Fi (rfkill block wifi).
# Fix:   logdoctor wifi -> rfkill unblock wifi
set -euo pipefail

if [[ "${1:-}" == "undo" ]]; then
  rfkill unblock wifi || true
  echo "Undone: Wi-Fi unblocked."
  exit 0
fi

rfkill block wifi
echo "Broken: Wi-Fi soft-blocked. Run 'logdoctor wifi' to diagnose."
