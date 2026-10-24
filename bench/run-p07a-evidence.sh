#!/usr/bin/env bash
# run-p07a-evidence.sh <image-name> <group> — run the P07a evidence stories one by one (clean tree required), each up to 3 times if the bench's start-up flake hits.
# Plain English: runs the stories whose results go into evidence/P07a/final/, stopping the emulator between runs. A failed run is repeated only if it failed
# during start-up (device attestation) and never because a check inside the story failed. Group "routes" = E30 + the seven update routes + a normal update.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
IMG="${1:?image name}"; GROUP="${2:-routes}"; export PHASE=P07a
mkdir -p evidence/P07a
note() { echo "[run] $*"; echo "$(date -u +%FT%TZ) [$IMG] $*" >> evidence/P07a/run-log.txt; }   # the runner log is kept in the repository evidence (retries and flakes are part of the record)
one() { # story suffix sets...
  story="$1"; suffix="$2"; shift 2
  for attempt in 1 2 3; do
    pkill -f qemu-system-arm 2>/dev/null; sleep 3
    # stories without an "image" variable boot the image that bench/.cache/current.mtd points to (older P05/P06 stories): point it at $IMG first
    if grep -q '^  image:' "$story"; then sets="--set image=$IMG $*"; else ln -sf "$IMG.static.mtd" bench/.cache/current.mtd; sets="$*"; fi
    SENTINEL_SETS="$sets" EVID_SUFFIX="$suffix" bench/run-story-evidence.sh "$story" && { note "PASS $story$suffix attempt $attempt"; return 0; }
    run=$(ls -td runs/*-"$(basename "$story" .yaml)" | head -1)
    if jq -e '[.steps[] | select(.ok==false)] | length > 0' "$run/result.json" >/dev/null 2>&1; then
      first=$(jq -r '[.steps[] | select(.ok==false)][0].block' "$run/result.json")
      case "$first" in trust/attestation-verdict|trust/attach-device|system/bmc-boot) note "FLAKE $story$suffix at $first (attempt $attempt)"; continue;; esac
    fi
    note "FAIL $story$suffix (a check inside the story failed)"; return 1
  done
  note "FAIL $story$suffix (start-up flake three times)"; return 1
}
case "$GROUP" in
  routes)
    one stories/e30-release-refused.yaml "" 
    for p in item-dbus legacy-dbus redfish-no-targets redfish-targets race-activation no-targets-json; do
      one stories/e30a-update-path-probe.yaml "-$p" --set path=$p --set expect=blocked
    done
    one stories/e30a-update-path-probe.yaml "-pldmtool-direct" --set path=pldmtool-direct
    one stories/e20b-update-one-pass.yaml ""
    ;;
  holds)
    for st in e32-hold-release e12-leak-tray e14-leak-during-update e22b-update-bad-firmware bad-night-in-the-rack e20b-update-one-pass; do one stories/$st.yaml ""; done
    ;;
  witness)
    for st in e33-ledger-witness e27-ledger-tamper e27b-ledger-delete e27c-ledger-truncate e05d-hold-survives-restart e20b-update-one-pass; do one stories/$st.yaml ""; done
    ;;
  h1-classic)
    one stories/e37-bmc-restart-classic.yaml ""
    ;;
  h1-recover)
    for n in 1 2 3; do one stories/e39-bmc-bad-image-prepared.yaml "-run$n"; done
    ;;
  h1-prepared)
    for n in 1 2 3; do one stories/e38-bmc-restart-prepared.yaml "-run$n"; done
    ;;
  timing)
    one stories/e36a-timing-slow-link.yaml ""
    one stories/e36b-timing-faster-link.yaml ""
    ;;
  timing2)
    one stories/e36c-timing-binding-1000.yaml ""
    one stories/e36d-timing-binding-2000.yaml ""
    ;;
  hardened)
    for st in e35a-hardened-update-one-pass e35b-hardened-bad-firmware e35c-hardened-heal; do one stories/$st.yaml ""; done
    ;;
  recover)
    one stories/e34c-bmc-good-image-kept.yaml ""
    for n in 1 2 3; do one stories/e34-bmc-recover.yaml "-run$n"; done
    one stories/e34b-bmc-recover-kernel.yaml ""
    ;;
  e33-redo)
    one stories/e33-ledger-witness.yaml ""
    ;;
  e32-redo)
    one stories/e32-hold-release.yaml ""
    ;;
  holds-redo)
    for st in e12-leak-tray e14-leak-during-update bad-night-in-the-rack; do one stories/$st.yaml ""; done
    ;;
  permit-redo)
    for st in e31c-reset-bmc-reboot; do one stories/$st.yaml ""; done
    ;;
  permit)
    for st in e31a-reset-forced-line e31b-reset-power-cycle e31c-reset-bmc-reboot e31d-reset-damaged-bank e20-update-staged e20b-update-one-pass e21-update-blocked-by-leak e22-corrupt-image e22c-running-bank-heal; do
      one stories/$st.yaml ""
    done
    ;;
esac
note "GROUP-DONE $GROUP"
