#!/usr/bin/env bash
# Break: create a systemd service that always fails.
# Fix:   systemctl disable --now logdoctor-test-fail
# Requires root.
set -euo pipefail

SERVICE="/etc/systemd/system/logdoctor-test-fail.service"

if [[ "${1:-}" == "undo" ]]; then
  systemctl disable --now logdoctor-test-fail >/dev/null 2>&1 || true
  rm -f "$SERVICE"
  systemctl daemon-reload >/dev/null 2>&1 || true
  echo "Undone: failing service removed."
  exit 0
fi

cat > "$SERVICE" <<'EOF'
[Unit]
Description=LogDoctor test failing service

[Service]
Type=oneshot
ExecStart=/bin/false
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now logdoctor-test-fail >/dev/null 2>&1 || true
echo "Broken: failing service installed. Run 'logdoctor boot' to diagnose."
