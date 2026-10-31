#!/usr/bin/env bash
# install.sh — runs ON the VM: python env, console build output, systemd unit, optional Caddy. Safe to re-run.
# Plain English: sets up the demo server once. It never opens a firewall port and never creates a login by itself.
# Usage (on the VM): scripts/demo-server/install.sh [--with-caddy]   Links: docs/DEMO-LIVE-SERVER.md
set -euo pipefail
REPO=/srv/sentinel-demo/repo
cd "$REPO"
sudo apt-get update -qq
sudo apt-get install -y -qq python3-venv python3-pip qemu-system-arm
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q -e . 2>&1 | tail -2
[ -f console/dist/index.html ] || { echo "console/dist missing: run 'make console-build' on the Mac and sync (vm.sh up does this)"; exit 1; }
sudo mkdir -p /etc/sentinel-demo
[ -f /etc/sentinel-demo/users ] || { echo "no logins yet: run make-user.py (see docs/DEMO-LIVE-SERVER.md) and copy the file to /etc/sentinel-demo/users"; exit 1; }
sudo chmod 600 /etc/sentinel-demo/users; sudo chown nurul /etc/sentinel-demo/users
sudo cp scripts/demo-server/sentinel-demo.service /etc/systemd/system/
sudo systemctl daemon-reload
if [ "${1:-}" = "--with-caddy" ]; then
  command -v caddy >/dev/null || sudo apt-get install -y -qq caddy
  sudo cp scripts/demo-server/Caddyfile /etc/caddy/Caddyfile
  sudo systemctl restart caddy
fi
sudo systemctl enable --now sentinel-demo
sleep 2; curl -fsS http://127.0.0.1:8765/api/health && echo " <- console is up on the VM (loopback only)"
