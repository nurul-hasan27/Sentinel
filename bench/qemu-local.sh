#!/usr/bin/env bash
# qemu-local.sh — run the emulated BMC on the Mac (QEMU -M ast2600-evb, TCG).
# Plain English: boots our OpenBMC image on your laptop so demos need no cloud hours.
# Emulated, not real hardware. See docs/phases/P01-demo-spine/PLAN.md (tasks 1-2).
# Usage: [INSTANCE=n] bench/qemu-local.sh up | down | smoke | status
# Sockets live in /tmp/sentinel (instance 0) or /tmp/sentinel-<n> (macOS limits unix socket paths to ~100 bytes).
# P08: several emulated BMCs side by side. INSTANCE=0 (default) is exactly what every older story uses (ports 2222 and 2443); instance n uses ports 2222+10n and 2443+10n.
# `down` without INSTANCE stops every instance (older flows call it to reset the bench); `INSTANCE=n down` stops only that one.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
IMG="${IMG:-$ROOT/bench/.cache/current.mtd}"   # symlink to the image in use (P00 image or P02 image with lanes)
INSTANCE_SET="${INSTANCE+yes}"; INSTANCE="${INSTANCE:-0}"
[[ "$INSTANCE" =~ ^[0-9]+$ ]] || { echo "INSTANCE must be a number" >&2; exit 2; }
BASE="${SENTINEL_RUN_BASE:-/tmp/sentinel}"                 # the base folder can be moved for tests
RUN=$BASE; [[ "$INSTANCE" != 0 ]] && RUN=$BASE-$INSTANCE
mkdir -p "$RUN"
SSH_PORT="${SSH_PORT:-$((2222 + 10 * INSTANCE))}"; HTTPS_PORT="${HTTPS_PORT:-$((2443 + 10 * INSTANCE))}"; PEER_PORT="${PEER_PORT:-$((8100 + INSTANCE))}"
XIP="${XIP:-off}"   # try XIP=on if boot is too slow
LANES="${LANES:-0}" # 1 = also expose UART1/UART2 as unix sockets (MCTP serial lanes A/B); all = also the I2C and USB MCTP devices (needs the patched OpenBMC QEMU), see docs/phases/P02-signal-lanes/PLAN.md
FORK="$ROOT/bench/.cache/qemu-build/out/qemu-system-arm"
QEMU_BIN="${QEMU:-qemu-system-arm}"; [[ "$LANES" == "all" && -z "${QEMU:-}" ]] && QEMU_BIN="$FORK"
TPM="${TPM:-0}"     # P09: 1 = a software TPM (swtpm) as a tpm-tis-i2c device on aspeed.i2c.bus.12 at 0x2e (QEMU's own documented place); emulated TPM, not a real chip
TPM_ARGS=()
if [[ "$TPM" == "1" ]]; then
  TPM_ARGS=(-chardev "socket,id=chrtpm,path=$RUN/swtpm.ctrl" -tpmdev emulator,id=tpm0,chardev=chrtpm
            -device "tpm-tis-i2c,tpmdev=tpm0,bus=aspeed.i2c.bus.12,address=0x2e")
fi
LANE_ARGS=()
if [[ "$LANES" == "1" || "$LANES" == "all" ]]; then
  LANE_ARGS=(-chardev "socket,id=la,path=$RUN/lane-serial-a.sock,server=on,wait=off" -serial chardev:la
             -chardev "socket,id=lb,path=$RUN/lane-serial-b.sock,server=on,wait=off" -serial chardev:lb)
fi
if [[ "$LANES" == "all" ]]; then
  # I2C lane: MCTP-over-I2C endpoint at 0x20 on bus 9 (the bus our device tree gives an mctp-i2c-controller); USB lane: DSP0283 device.
  LANE_ARGS+=(-chardev "socket,id=li,path=$RUN/lane-i2c.sock,server=on,wait=off" -device "mctp-i2c-bridge,bus=aspeed.i2c.bus.9,address=0x20,chardev=li"
              -chardev "socket,id=lj,path=$RUN/lane-i2c-b.sock,server=on,wait=off" -device "mctp-i2c-bridge,bus=aspeed.i2c.bus.9,address=0x21,chardev=lj"
              -chardev "socket,id=lu,path=$RUN/lane-usb.sock,server=on,wait=off" -device "usb-mctp,chardev=lu")
fi

case "${1:?usage: qemu-local.sh up|down|smoke|status}" in
  up)
    if [[ -f "$RUN/qemu.pid" ]] && kill -0 "$(cat "$RUN/qemu.pid")" 2>/dev/null; then echo "already running"; exit 0; fi
    rm -f "$RUN"/qmp.sock "$RUN"/serial.sock "$RUN"/serial.log "$RUN"/lane-*.sock
    date +%s > "$RUN/started_at"
    if [[ "$TPM" == "1" ]]; then     # the TPM's state folder lives under the run folder; it starts empty each boot unless TPM_KEEP=1 (kept state = the same TPM across restarts)
      [[ "${TPM_KEEP:-0}" == "1" ]] || rm -rf "$RUN/tpmstate"
      mkdir -p "$RUN/tpmstate"; rm -f "$RUN/swtpm.ctrl"
      nohup swtpm socket --tpm2 --tpmstate dir="$RUN/tpmstate" --ctrl type=unixio,path="$RUN/swtpm.ctrl" --flags not-need-init > "$RUN/swtpm.out" 2>&1 &
      echo $! > "$RUN/swtpm.pid"
      for _ in $(seq 1 50); do [[ -S "$RUN/swtpm.ctrl" ]] && break; sleep 0.2; done     # QEMU must not start before the TPM socket exists
    fi
    nohup "$QEMU_BIN" -name "sentinel-bmc$INSTANCE" -M "ast2600-evb,execute-in-place=$XIP" -m 1024 -nographic -snapshot \
      -drive file="$IMG",format=raw,if=mtd \
      -nic "user,model=ftgmac100,hostfwd=tcp:127.0.0.1:${SSH_PORT}-:22,hostfwd=tcp:127.0.0.1:${HTTPS_PORT}-:443,hostfwd=tcp:127.0.0.1:${PEER_PORT}-:8090" \
      -chardev "socket,id=s0,path=$RUN/serial.sock,server=on,wait=off,logfile=$RUN/serial.log" -serial chardev:s0 \
      "${LANE_ARGS[@]+"${LANE_ARGS[@]}"}" "${TPM_ARGS[@]+"${TPM_ARGS[@]}"}" \
      -qmp "unix:$RUN/qmp.sock,server=on,wait=off" \
      > "$RUN/qemu.out" 2>&1 &
    echo $! > "$RUN/qemu.pid"; echo "started pid $(cat "$RUN/qemu.pid") (XIP=$XIP, lanes=$LANES, qemu=$(basename "$(dirname "$(dirname "$QEMU_BIN")")")/$(basename "$QEMU_BIN"))" ;;
  down)
    if [[ -z "$INSTANCE_SET" ]]; then                 # no instance named: reset the whole bench
      for d in "$BASE" "$BASE"-[0-9]*; do
        [[ -f "$d/qemu.pid" ]] && kill "$(cat "$d/qemu.pid")" 2>/dev/null || true
        rm -f "$d/qemu.pid"
        [[ -f "$d/swtpm.pid" ]] && kill "$(cat "$d/swtpm.pid")" 2>/dev/null || true
        rm -f "$d/swtpm.pid"
      done
    else
      [[ -f "$RUN/qemu.pid" ]] && kill "$(cat "$RUN/qemu.pid")" 2>/dev/null || true
      rm -f "$RUN/qemu.pid"
      [[ -f "$RUN/swtpm.pid" ]] && kill "$(cat "$RUN/swtpm.pid")" 2>/dev/null || true
      rm -f "$RUN/swtpm.pid"
    fi
    echo stopped ;;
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
