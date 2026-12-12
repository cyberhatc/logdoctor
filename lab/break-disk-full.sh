#!/usr/bin/env bash
# Break: fill the root disk with a big file (bounded to 1 GB to stay safe).
# Fix:   delete /root/logdoctor-disk-fill.img
# Requires root.
set -euo pipefail

FILL_FILE="/root/logdoctor-disk-fill.img"

if [[ "${1:-}" == "undo" ]]; then
  rm -f "$FILL_FILE"
  echo "Undone: fill file removed."
  exit 0
fi

if [[ ! -f "$FILL_FILE" ]]; then
  dd if=/dev/zero of="$FILL_FILE" bs=1M count=1024 status=progress 2>&1 || true
fi
echo "Broken: root disk filled with $FILL_FILE. Run 'logdoctor disk' to diagnose."
