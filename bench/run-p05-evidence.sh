#!/usr/bin/env bash
# run-p05-evidence.sh — the P05 evidence batch: new stories, failover stories 3x in a row, and the P01-P04 regression on the P05 image.
# Plain English: runs every story that matters for P05 one after another from a clean tree and writes a one-line result for each.
# Needs the P05 image as bench/.cache/current.mtd. Do not use the computer for heavy work while it runs (late answers, LATENCY.md).
set -uo pipefail
cd "$(dirname "$0")/.."
OUT="${OUT:-/tmp/p05-evidence-summary.txt}"; : > "$OUT"
run() { local phase="$1" story="$2" suffix="${3:-}"; if PHASE="$phase" EVID_SUFFIX="$suffix" bench/run-story-evidence.sh "stories/$story.yaml" > "/tmp/p05-run-$story$suffix.log" 2>&1; then echo "PASS $phase $story$suffix" >> "$OUT"; else echo "FAIL $phase $story$suffix $(tail -n 1 "/tmp/p05-run-$story$suffix.log" | cut -c1-160)" >> "$OUT"; fi; }
for s in e12-leak-tray e12b-leak-drip-pan e13-pump-fail e14-leak-during-update bad-night-in-the-rack e04-amd-cper-redfish e05-fatal-drain; do run P05 "$s"; done
for s in e02-lane-cut hbm-error-cable-cut e03-switch-time three-lane-failover path-switch; do for r in 1 2 3; do run P05-failover "$s" "-r$r"; done; done
for s in hello-bmc reboot-check e01-lane-a e05b-corrected-no-hold e05c-hold-blocks-reboot e05d-hold-survives-restart e27-ledger-tamper e27b-ledger-delete e27c-ledger-truncate hbm-error-to-verdict lane-i2c lane-usb \
         e06-genuine-device e07-stolen-cert e08-tampered-fw e09-unknown-cert e10-two-endpoints e10b-silent-device e11-pqc-device forged-part-refused; do run P05-regression "$s"; done
echo "BATCH-DONE" >> "$OUT"
