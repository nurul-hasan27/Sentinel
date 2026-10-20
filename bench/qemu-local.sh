#!/usr/bin/env bash
# qemu-local.sh — run the emulated BMC on the Mac (QEMU -M ast2600-evb, TCG).
# Plain English: boots our OpenBMC image on your laptop so demos need no cloud hours.
# Emulated, not real hardware. See docs/phases/P01-demo-spine/PLAN.md (tasks 1-2).
# Usage: bench/qemu-local.sh up | down | smoke | status
# Sockets live in /tmp/sentinel (macOS limits unix socket paths to ~100 bytes).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
IMG="${IMG:-$ROOT/bench/.cache/current.mtd}"   # symlink to the image in use (P00 image or P02 image with lanes)
RUN=/tmp/sentinel; mkdir -p "$RUN"
SSH_PORT="${SSH_PORT:-2222}"; HTTPS_PORT="${HTTPS_PORT:-2443}"
XIP="${XIP:-off}"   # try XIP=on if boot is too slow
LANES="${LANES:-0}" # 1 = also expose UART1/UART2 as unix sockets (MCTP serial lanes A/B), see docs/phases/P02-signal-lanes/PLAN.md
LANE_ARGS=()
if [[ "$LANES" == "1" ]]; then
  LANE_ARGS=(-chardev "socket,id=la,path=$RUN/lane-serial-a.sock,server=on,wait=off" -serial chardev:la
             -chardev "socket,id=lb,path=$RUN/lane-serial-b.sock,server=on,wait=off" -serial chardev:lb)
fi

case "${1:?usage: qemu-local.sh up|down|smoke|status}" in
  up)
    if [[ -f "$RUN/qemu.pid" ]] && kill -0 "$(cat "$RUN/qemu.pid")" 2>/dev/null; then echo "already running"; exit 0; fi
    rm -f "$RUN"/qmp.sock "$RUN"/serial.sock "$RUN"/serial.log "$RUN"/lane-*.sock
    date +%s > "$RUN/started_at"
    nohup qemu-system-arm -M "ast2600-evb,execute-in-place=$XIP" -m 1024 -nographic -snapshot \
      -drive file="$IMG",format=raw,if=mtd \
      -nic "user,model=ftgmac100,hostfwd=tcp:127.0.0.1:${SSH_PORT}-:22,hostfwd=tcp:127.0.0.1:${HTTPS_PORT}-:443" \
      -chardev "socket,id=s0,path=$RUN/serial.sock,server=on,wait=off,logfile=$RUN/serial.log" -serial chardev:s0 \
      "${LANE_ARGS[@]+"${LANE_ARGS[@]}"}" \
      -qmp "unix:$RUN/qmp.sock,server=on,wait=off" \
      > "$RUN/qemu.out" 2>&1 &
    echo $! > "$RUN/qemu.pid"; echo "started pid $(cat "$RUN/qemu.pid") (XIP=$XIP)" ;;
  down)
    [[ -f "$RUN/qemu.pid" ]] && kill "$(cat "$RUN/qemu.pid")" 2>/dev/null || true
    rm -f "$RUN/qemu.pid"; echo stopped ;;
  status)
    [[ -f "$RUN/qemu.pid" ]] && kill -0 "$(cat "$RUN/qemu.pid")" 2>/dev/null && echo running || echo stopped ;;
  smoke)
    start=$(cat "$RUN/started_at" 2>/dev/null || date +%s)
    for i in $(seq 1 120); do
      code=$(curl -sk --max-time 5 -o "$RUN/serviceroot.json" -w '%{http_code}' "https://127.0.0.1:${HTTPS_PORT}/redfish/v1" || true)
      if [[ "$code" == "200" ]]; then
        echo "SMOKE PASS: ServiceRoot HTTP 200, boot-to-Redfish $(( $(date +%s) - start )) s (XIP=$XIP)"; exit 0
      fi
      sleep 5
    done
    echo "SMOKE FAIL: last HTTP code ${code:-none}"; tail -n 15 "$RUN/serial.log" 2>/dev/null || true; exit 1 ;;
esac
