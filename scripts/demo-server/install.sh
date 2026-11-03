#!/usr/bin/env bash
# install.sh — runs ON the VM: python env, console build output, systemd unit, optional Caddy. Safe to re-run.
# Plain English: sets up the demo server once. It never opens a firewall port and never creates a login by itself.
# Usage (on the VM): scripts/demo-server/install.sh [--with-caddy]   (DEMO_HOST=name in the environment = real certificate)   Links: docs/DEMO-LIVE-SERVER.md
set -euo pipefail
REPO=/srv/sentinel-demo/repo
cd "$REPO"
sudo apt-get update -qq
sudo apt-get install -y -qq python3-venv python3-pip qemu-system-arm
[ -d .venv ] || python3 -m venv .venv
# The VM has Python 3.12 (Ubuntu 24.04); pyproject asks for 3.14 (the Mac). The orchestrator runs on 3.12 (checked 2026-11-03: its tests import and pass), so the
# version check is waived and the pinned dependencies are installed from the lock file.
.venv/bin/pip install -q --ignore-requires-python -e . 2>&1 | tail -2
.venv/bin/pip install -q -r orchestrator/requirements.lock 2>&1 | tail -2
[ -f console/dist/index.html ] || { echo "console/dist missing: run 'make console-build' on the Mac and sync (vm.sh up does this)"; exit 1; }
sudo mkdir -p /etc/sentinel-demo
[ -f /etc/sentinel-demo/users ] || { echo "no logins yet: run make-user.py (see docs/DEMO-LIVE-SERVER.md) and copy the file to /etc/sentinel-demo/users"; exit 1; }
sudo chmod 600 /etc/sentinel-demo/users; sudo chown nurul /etc/sentinel-demo/users
mkdir -p /srv/sentinel-demo/home
sudo cp scripts/demo-server/sentinel-demo.service /etc/systemd/system/
sudo systemctl daemon-reload
if [ "${1:-}" = "--with-caddy" ]; then
  command -v caddy >/dev/null || sudo apt-get install -y -qq caddy
  if [ -n "${DEMO_HOST:-}" ]; then sed "s/DEMO_HOST_PLACEHOLDER/$DEMO_HOST/" scripts/demo-server/Caddyfile.domain | sudo tee /etc/caddy/Caddyfile >/dev/null
  else sudo cp scripts/demo-server/Caddyfile.internal /etc/caddy/Caddyfile; fi
  sudo systemctl restart caddy
fi
sudo systemctl enable --now sentinel-demo
sleep 2; curl -fsS http://127.0.0.1:8765/api/health && echo " <- console is up on the VM (loopback only)"
