#!/usr/bin/env bash
# ─── Install systemd oneshot service to pull overnight GHCR images on VM boot ─
# When Azure Logic App starts vericite-vm at 07:30:00 VN, Docker immediately
# starts the existing containers (restart: unless-stopped), and this oneshot
# service pulls any newer image pushed overnight without blocking SSH/boot.

set -euo pipefail

cat <<'EOF' | sudo tee /etc/systemd/system/vericite-boot-sync.service >/dev/null
[Unit]
Description=VeriCite Boot Image Sync (pulls overnight GHCR updates on VM startup)
After=docker.service network-online.target
Wants=network-online.target

[Service]
Type=oneshot
ExecStart=/bin/bash /opt/vericite/deploy-on-vm.sh
RemainAfterExit=no
TimeoutStartSec=240

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable vericite-boot-sync.service
echo "[OK] vericite-boot-sync.service installed and enabled."
