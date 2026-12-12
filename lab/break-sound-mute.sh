#!/usr/bin/env bash
# Break: mute the Master audio channel.
# Fix:   logdoctor sound -> amixer set Master unmute
set -euo pipefail

if [[ "${1:-}" == "undo" ]]; then
  amixer set Master unmute >/dev/null 2>&1 || true
  echo "Undone: Master unmuted."
  exit 0
fi

amixer set Master mute >/dev/null 2>&1 || true
echo "Broken: Master audio muted. Run 'logdoctor sound' to diagnose."
