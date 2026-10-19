#!/usr/bin/env bash
# qemu.sh — start/stop the emulated BMC (QEMU -M ast2600-evb) and smoke-test it.
# Plain English: boots our OpenBMC image in an emulator and checks it answers Redfish.
# Emulated, not real hardware. See docs/phases/P00-bench/PLAN.md (task 8).
# Usage: bench/qemu.sh up | down | smoke
set -euo pipefail
BASE=/srv/sentinel
IMG="${IMG:-$BASE/build/evb-ast2600/tmp/deploy/images/evb-ast2600/obmc-phosphor-image-evb-ast2600.static.mtd}"
RUN="$BASE/run"; mkdir -p "$RUN"
SSH_PORT=2222; HTTPS_PORT=2443

case "${1:?usage: qemu.sh up|down|smoke}" in
  up)
    [[ -f "$RUN/qemu.pid" ]] && kill -0 "$(cat "$RUN/qemu.pid")" 2>/dev/null && { echo "already running"; exit 0; }
    nohup qemu-system-arm -m 1024 -M ast2600-evb -nographic -snapshot \
      -drive file="$IMG",format=raw,if=mtd \
      -net nic -net "user,hostfwd=tcp:127.0.0.1:${SSH_PORT}-:22,hostfwd=tcp:127.0.0.1:${HTTPS_PORT}-:443,hostname=qemu" \
      > "$RUN/serial.log" 2>&1 &
    echo $! > "$RUN/qemu.pid"; echo "started pid $(cat "$RUN/qemu.pid"); serial log: $RUN/serial.log" ;;
  down)
    [[ -f "$RUN/qemu.pid" ]] && kill "$(cat "$RUN/qemu.pid")" 2>/dev/null || true
    rm -f "$RUN/qemu.pid"; echo stopped ;;
  smoke)
    for i in $(seq 1 60); do
      code=$(curl -sk -o "$RUN/serviceroot.json" -w '%{http_code}' "https://127.0.0.1:${HTTPS_PORT}/redfish/v1" || true)
      [[ "$code" == "200" ]] && { echo "SMOKE PASS: ServiceRoot HTTP 200 after ~$((i*10))s"; head -c 400 "$RUN/serviceroot.json"; echo; exit 0; }
      sleep 10
    done
    echo "SMOKE FAIL: last HTTP code ${code:-none}"; tail -n 20 "$RUN/serial.log"; exit 1 ;;
esac
