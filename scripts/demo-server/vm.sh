#!/usr/bin/env bash
# vm.sh — start/stop the hosted live demo on the cloud VM. Behind `make demo-server-up` / `demo-server-down`.
# Plain English: turns the paid VM on, copies the project, starts the console; or stops everything and
# DEALLOCATES the VM so billing stops. It refuses to touch the cloud unless you say DEMO_CONFIRM=yes.
# Usage: DEMO_CONFIRM=yes scripts/demo-server/vm.sh up|down|status      (without DEMO_CONFIRM it only prints what it would do)
# Never opens a firewall port: the checklist in docs/DEMO-LIVE-SERVER.md says who does that and when.
set -euo pipefail
RG=${RG:-rg-sentinel}; VM=${VM:-sentinel-vm}; USER_=${VM_USER:-nurul}; KEY=${KEY:-$HOME/.ssh/sentinel_azure}
cd "$(dirname "$0")/../.."
run() { if [ "${DEMO_CONFIRM:-}" = yes ]; then echo "+ $*"; "$@"; else echo "[dry run] $*"; fi; }
ip() { az vm show -d -g "$RG" -n "$VM" --query publicIps -o tsv; }
ssh_() { ssh -i "$KEY" -o StrictHostKeyChecking=accept-new "$USER_@$(ip)" "$@"; }
case "${1:?up|down|status}" in
  status)
    az vm get-instance-view -g "$RG" -n "$VM" --query "instanceView.statuses[?starts_with(code,'PowerState')].displayStatus" -o tsv ;;
  up)
    echo "COST: Standard_D4s_v4 is about \$0.19 per hour while running (estimate). Remember: demo-server-down when done."
    run az vm start -g "$RG" -n "$VM"
    [ "${DEMO_CONFIRM:-}" = yes ] || { echo "[dry run] then: build console, rsync repo + users file to the VM, run install.sh, print the access line"; exit 0; }
    echo "VM IP is now $(ip) (it changes at every start). The firewall rule for the viewer's address must already exist (docs/DEMO-LIVE-SERVER.md, step 3)."
    [ -f console/dist/index.html ] || make console-build
    .venv/bin/python -W ignore scripts/build_demo_static.py --runs build/demo-runs     # the curated saved runs (demo/bundles.txt) become the hosted runs/
    ssh_ 'sudo mkdir -p /srv/sentinel-demo/repo && sudo chown -R "$USER" /srv/sentinel-demo'
    rsync -az --delete -e "ssh -i $KEY -o StrictHostKeyChecking=accept-new" \
      --exclude .git --exclude .claude --exclude .github --exclude '*.zip' --exclude .pytest_cache --exclude runs --exclude build --exclude node_modules --exclude '.venv' --exclude 'bench/.cache' --exclude '*.mtd' --exclude 'evidence/*/stall-bundles' --exclude 'evidence/**/*.jsonl' --exclude 'evidence/**/*.pcap' --exclude 'evidence/**/*.cast' --exclude 'evidence/P10-raw' \
      ./ "$USER_@$(ip):/srv/sentinel-demo/repo/"
    rsync -az --delete -e "ssh -i $KEY" build/demo-runs/ "$USER_@$(ip):/srv/sentinel-demo/repo/runs/"
    [ -f build/demo-users ] && scp -i "$KEY" build/demo-users "$USER_@$(ip):/tmp/demo-users" && ssh_ 'sudo mkdir -p /etc/sentinel-demo && sudo mv /tmp/demo-users /etc/sentinel-demo/users'
    ssh_ "echo SENTINEL_GIT_SHA=$(git rev-parse HEAD) > /srv/sentinel-demo/build.env"
    ssh_ "DEMO_HOST='${DEMO_HOST:-}' bash /srv/sentinel-demo/repo/scripts/demo-server/install.sh ${DEMO_CADDY:+--with-caddy}"
    echo "Open it through an SSH tunnel:  ssh -i $KEY -L 8443:127.0.0.1:8765 $USER_@$(ip)   then  http://localhost:8443"
    echo "Flash images (large) are copied separately for live runs: scripts/demo-server/vm.sh push-images" ;;
  push-images)
    # P10: only the two final images (about 134 MB), not the 46 older ones. Then make "current" point at the default one.
    run ssh_ 'mkdir -p /srv/sentinel-demo/repo/bench/.cache'
    run rsync -avz --progress -e "ssh -i $KEY" bench/.cache/evb-ast2600-p10.static.mtd bench/.cache/evb-ast2600-p10-hardened.static.mtd "$USER_@$(ip):/srv/sentinel-demo/repo/bench/.cache/"
    run ssh_ 'cd /srv/sentinel-demo/repo/bench/.cache && ln -sfn evb-ast2600-p10.static.mtd current.mtd && sha256sum evb-ast2600-p10.static.mtd evb-ast2600-p10-hardened.static.mtd' ;;
  down)
    run ssh_ 'sudo systemctl stop sentinel-demo caddy 2>/dev/null || true'
    run az vm deallocate -g "$RG" -n "$VM"
    echo "Check it says 'VM deallocated':"; run az vm get-instance-view -g "$RG" -n "$VM" --query "instanceView.statuses[1].displayStatus" -o tsv ;;
esac
