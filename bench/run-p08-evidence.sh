#!/usr/bin/env bash
# run-p08-evidence.sh <image-name> <group> — run the P08 evidence stories one by one (clean tree required), each up to 3 times if the bench's start-up flake hits.
# Plain English: runs the stories whose results go into evidence/P08/final/, stopping the emulator between runs. A failed run is repeated only if it failed
# during start-up (device attestation) and never because a check inside the story failed. Groups: "new" = the P08 stories (E24, E25, E25b, E26, E40, E41 several times each); the others re-run the P07a set as regression on the P08 image.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
IMG="${1:?image name}"; GROUP="${2:-routes}"; case "$IMG" in *hardened*) export SENTINEL_IMAGE_HARDENED="$IMG";; *) export SENTINEL_IMAGE_DEFAULT="$IMG";; esac; export PHASE="${PHASE:-P08}"
mkdir -p evidence/P08
note() { echo "[run] $*"; echo "$(date -u +%FT%TZ) [$IMG] $*" >> evidence/P08/run-log.txt; }   # the runner log is kept in the repository evidence (retries and flakes are part of the record)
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
  new)
    for n in 1 2 3; do one stories/e24-rack-aggregation.yaml "-run$n"; done
    for n in 1 2 3; do one stories/e25-bmc-failover.yaml "-run$n"; done
    for n in 1 2 3; do one stories/e25b-split-brain.yaml "-run$n"; done
    for n in 1 2 3; do one stories/e26-surge-capping.yaml "-run$n"; done
    for n in 1 2 3; do one stories/e26-surge-capping.yaml "-capfail-run$n" --set cap_fail=true; done
    for n in 1 2 3; do one stories/e40-metrics-and-carbon.yaml "-run$n"; done
    for n in 1 2 3 4 5 6; do one stories/e41-lane-recovery.yaml "-run$n"; done
    ;;
  rerun)   # E24 after the rack-view block got a retry for the first list request, and E25b after one run stepped down in 10.3 s; the failed bundles are kept in evidence/P08/superseded/
    for n in 1 2 3; do one stories/e24-rack-aggregation.yaml "-run$n"; done
    for n in 1 2 3; do one stories/e25b-split-brain.yaml "-run$n"; done
    ;;
  pair)   # E25 and E25b again: their env.json named the bench default image instead of the booted one (fixed in scale/peer-pair); old bundles kept in evidence/P08/superseded/
    for n in 1 2 3; do one stories/e25-bmc-failover.yaml "-run$n"; done
    for n in 1 2 3; do one stories/e25b-split-brain.yaml "-run$n"; done
    ;;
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
  regression)
    export PHASE=P08-regression
    for st in e20b-update-one-pass e20-update-staged e21-update-blocked-by-leak e21b-update-blocked-quarantined e22-corrupt-image e22b-update-bad-firmware e22c-running-bank-heal e23-health-window e23b-heal e23c-dark-time \
              e15-route-sweep e16-ipmi-default-key e17-posture-default e17a-first-login-default e18-bad-image-default e18b-default-unsigned e18c-default-wrongkey e19-cve-watch hello-bmc reboot-check \
              e01-lane-a e04-amd-cper-redfish e05-fatal-drain e05b-corrected-no-hold e05c-hold-blocks-reboot e05d-hold-survives-restart e27-ledger-tamper e27b-ledger-delete e27c-ledger-truncate \
              hbm-error-to-verdict e02-lane-cut hbm-error-cable-cut e03-switch-time three-lane-failover path-switch lane-i2c lane-usb e06-genuine-device e07-stolen-cert e08-tampered-fw e09-unknown-cert \
              e10-two-endpoints e10b-silent-device e11-pqc-device forged-part-refused e12-leak-tray e12b-leak-drip-pan e13-pump-fail e14-leak-during-update bad-night-in-the-rack \
              e30-release-refused e31a-reset-forced-line e31b-reset-power-cycle e31c-reset-bmc-reboot e31d-reset-damaged-bank e32-hold-release e33-ledger-witness e34c-bmc-good-image-kept; do
      one stories/$st.yaml "" || true
    done
    ;;
  regression-rerun)
    export PHASE=P08-regression
    for st in e20-update-staged e23-health-window e17-posture-default e18c-default-wrongkey; do one stories/$st.yaml "" || true; done
    ;;
  lanes-final)
    export PHASE=P08-regression
    for n in 1 2 3; do one stories/three-lane-failover.yaml "-run$n" || true; done
    for st in lane-i2c lane-usb path-switch e02-lane-cut e03-switch-time hbm-error-cable-cut; do one stories/$st.yaml "" || true; done
    ;;
  lanes-settle)
    export PHASE=P08-regression
    for n in 1 2 3; do one stories/three-lane-failover.yaml "-run$n" || true; done
    ;;
  regression-rerun2)
    export PHASE=P08-regression
    for st in e22c-running-bank-heal e22c-running-bank-heal three-lane-failover; do one stories/$st.yaml "" || true; done
    ;;
  regression-e17)
    export PHASE=P08-regression
    one stories/e17-posture-default.yaml ""
    ;;
  regression-shield-default)
    export PHASE=P08-regression
    for st in e16-ipmi-default-key e17-posture-default e17a-first-login-default e18-bad-image-default e18b-default-unsigned e18c-default-wrongkey; do one stories/$st.yaml "" || true; done
    ;;
  regression-shield-hardened)
    export PHASE=P08-regression
    for st in e15b-route-sweep-hardened e16b-ipmi-hardened e17-posture-hardened e17a-first-login-hardened e18-bad-image-hardened; do one stories/$st.yaml "" || true; done
    ;;
  regression-hardened)
    export PHASE=P08-regression
    for st in e17a-first-login-hardened e17-posture-hardened e18-bad-image-hardened e16b-ipmi-hardened e15b-route-sweep-hardened e35a-hardened-update-one-pass e35b-hardened-bad-firmware e35c-hardened-heal; do one stories/$st.yaml "" || true; done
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
