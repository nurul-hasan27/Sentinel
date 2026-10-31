#!/usr/bin/env bash
# local-dry-run.sh — tries the hosted-demo login on this Mac (localhost). No cloud, no money, no firewall.
# Plain English: starts the console behind the login with a throwaway users file and checks that a viewer
# can look and replay but cannot start a run, that an operator can, and that a wrong password is refused.
# Usage: scripts/demo-server/local-dry-run.sh      Links: docs/DEMO-LIVE-SERVER.md
set -euo pipefail
cd "$(dirname "$0")/../.."
PORT=${PORT:-8791}; T=$(mktemp -d); trap 'kill $PID 2>/dev/null || true; rm -rf "$T"' EXIT
VP=$(.venv/bin/python scripts/demo-server/make-user.py "$T/users" viewer1 viewer | sed -n 's/.*: //p' | tail -1)
OP=$(.venv/bin/python scripts/demo-server/make-user.py "$T/users" operator1 operator | sed -n 's/.*: //p' | tail -1)
SENTINEL_DEMO_USERS="$T/users" .venv/bin/sentinel serve --host 127.0.0.1 --port "$PORT" & PID=$!
for i in $(seq 1 30); do curl -fs "http://127.0.0.1:$PORT/api/health" >/dev/null && break; sleep 0.5; done
U=http://127.0.0.1:$PORT; fail=0
chk() { local want=$1 got=$2 what=$3; if [ "$want" = "$got" ]; then echo "ok   $what ($got)"; else echo "FAIL $what: wanted $want, got $got"; fail=1; fi; }
code() { curl -s -o /dev/null -w '%{http_code}' "$@"; }
chk 200 "$(code $U/api/health)" "health is open"
chk 401 "$(code $U/api/stories)" "no login is refused"
chk 401 "$(code -u viewer1:wrong $U/api/stories)" "wrong password is refused"
chk 200 "$(code -u viewer1:$VP $U/api/stories)" "viewer can list stories"
chk 200 "$(code -u viewer1:$VP $U/api/runs)" "viewer can list runs"
chk 403 "$(code -u viewer1:$VP -X POST -H 'content-type: application/json' -d '{"story":"hello-bmc.yaml"}' $U/api/run)" "viewer cannot start a run"
chk 403 "$(code -u viewer1:$VP -X POST -H 'content-type: application/json' -d '{"name":"x","yaml_text":"x"}' $U/api/stories)" "viewer cannot save a story"
chk 403 "$(code -u viewer1:$VP "$U/api/runs/x/raw/serial.jsonl?ref=1")" "viewer cannot open raw probe records"
chk 404 "$(code -u operator1:$OP "$U/api/runs/x/raw/serial.jsonl?ref=1")" "operator passes the gate (then 404: no such run)"
chk 403 "$(code -u viewer1:$VP -X POST -H 'content-type: application/json' -d '{"yaml_text":"x"}' $U/api/validate)" "viewer cannot use the story checker"
chk 200 "$(code -u operator1:$OP -X POST -H 'content-type: application/json' -d '{"yaml_text":"story: x\ntitle: x\nsteps: []\n"}' $U/api/validate)" "operator passes the gate for POST"
.venv/bin/python - "$U" "$VP" "$OP" <<'PY'
import sys, asyncio, base64, websockets
u, vp, op = sys.argv[1].replace("http", "ws"), sys.argv[2], sys.argv[3]
async def t(name, pw, path):
    h = {"Authorization": "Basic " + base64.b64encode(f"{name}:{pw}".encode()).decode()}
    try:
        async with websockets.connect(u + path, additional_headers=h) as w:
            await w.recv(); return "open"
    except Exception as e: return "refused"
async def main(): return await asyncio.gather(t("viewer1", vp, "/ws/run/x"), t("viewer1", vp, "/ws/replay/x"), t("operator1", op, "/ws/run/x"))
r = asyncio.run(main())
print("websocket viewer live:", r[0], "| viewer replay:", r[1], "| operator live:", r[2])
sys.exit(0 if r[0] == "refused" and r[1] == "open" and r[2] == "open" else 1)
PY
echo; [ $fail = 0 ] && echo "DRY RUN PASSED" || { echo "DRY RUN FAILED"; exit 1; }
