#!/usr/bin/env bash
# run-p09-a1-regression.sh <image-name> <group> — copy of run-p09-evidence.sh that saves to evidence/P09-A1/ (so the s17 evidence is not overwritten); used for the ledger-fix image s18 (AMENDMENT-1).
# Plain English: runs the stories whose results go into evidence/P09-A1/final/, stopping the emulator between runs. A failed run is repeated only if it failed
# during start-up (device attestation) and never because a check inside the story failed. Groups: "stageA" = the new Stage A stories, "series" = the
# three-lane stall series, "regress-a" = a short regression set on the new image (the full regression is Stage B).
# Usage: bench/run-p09-evidence.sh evb-ast2600-p09-s17 stageA          (IMG_OLD=evb-ast2600-p08-s15 is the "old" image of the E39b swap)
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
IMG="${1:?image name}"; GROUP="${2:-stageA}"; IMG_OLD="${IMG_OLD:-evb-ast2600-p08-s15}"
case "$IMG" in *hardened*) export SENTINEL_IMAGE_HARDENED="$IMG";; *) export SENTINEL_IMAGE_DEFAULT="$IMG";; esac; export PHASE="${PHASE:-P09-A1}"
mkdir -p evidence/P09-A1
note() { echo "[run] $*"; echo "$(date -u +%FT%TZ) [$IMG] $*" >> evidence/P09-A1/run-log.txt; }   # the runner log is kept in the repository evidence (retries and flakes are part of the record)
one() { # story suffix sets...
  story="$1"; suffix="$2"; shift 2
  # A1 additions: skip a story that already has a PASS line in this log (resume after an interruption), and wait (up to 60 min) while someone else has uncommitted changes outside evidence/, because the evidence wrapper refuses a dirty tree
  grep -q "\] PASS $story$suffix attempt" evidence/P09-A1/run-log.txt 2>/dev/null && { echo "[run] already passed: $story$suffix"; return 0; }
  for _w in $(seq 1 60); do [[ -z "$(git status --porcelain -- . ':!evidence')" ]] && break; echo "[run] waiting: working tree not clean"; sleep 60; done
  for attempt in 1 2 3; do
    pkill -f qemu-system-arm 2>/dev/null; sleep 3
    # stories without an "image" variable boot the image that bench/.cache/current.mtd points to: point it at $IMG first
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
  stageA)
    for n in 1 2 3; do one stories/e31e-staged-update-survives-bmc-reboot.yaml "-run$n" || true; done
    for n in 1 2 3; do one stories/e42-tpm-ledger-key.yaml "-clear-run$n" --set fault=tpm-clear || true; done
    for n in 1 2 3; do one stories/e42-tpm-ledger-key.yaml "-removed-run$n" --set fault=tpm-removed || true; done
    for n in 1 2 3; do one stories/e32b-hold-release-redfish.yaml "-run$n" || true; done
    for n in 1 2 3; do one stories/e40b-metrics-vs-redfish.yaml "-run$n" || true; done
    for n in 1 2 3; do one stories/e41b-lane-reset-rediscovery.yaml "-run$n" || true; done
    for n in 1 2 3; do one stories/e24b-satellite-restart-and-holds.yaml "-run$n" || true; done
    for n in 1 2 3; do one stories/e39b-standby-first-update.yaml "-run$n" --set image_old=$IMG_OLD --set image_new=$IMG --set expect_change=true || true; done
    ;;
  e39b-redo)   # env.json of the first three E39b bundles named only the old image; the block now lists every image it booted (old bundles kept in evidence/P09-A1/superseded/)
    for n in 1 2 3; do one stories/e39b-standby-first-update.yaml "-run$n" --set image_old=$IMG_OLD --set image_new=$IMG --set expect_change=true || true; done
    ;;
  flagship)   # the three flagship stories, three runs each, default image
    for n in 1 2 3; do one stories/bad-night-in-the-rack.yaml "-run$n" || true; done
    for n in 1 2 3; do one stories/flagship-update-under-fire.yaml "-run$n" || true; done
    for n in 1 2 3; do one stories/flagship-rack-day.yaml "-run$n" || true; done
    ;;
  flagship2)   # update-under-fire and rack-day: the first attempt was stopped because the tree was changed during run 1
    for n in 1 2 3; do one stories/flagship-update-under-fire.yaml "-run$n" || true; done
    for n in 1 2 3; do one stories/flagship-rack-day.yaml "-run$n" || true; done
    ;;
  redo-b)   # E24b (restart time was counted from after the boot) and E39b (version check could not fail) changed after the verifier review; old bundles in evidence/P09-A1/superseded/
    for n in 1 2 3; do one stories/e24b-satellite-restart-and-holds.yaml "-run$n" || true; done
    for n in 1 2 3; do one stories/e39b-standby-first-update.yaml "-run$n" --set image_old=$IMG_OLD --set image_new=$IMG --set expect_change=true || true; done
    ;;
  stageA-hardened)   # one run of each Stage A story on the hardened image (the three-run set is on the default image)
    one stories/e31e-staged-update-survives-bmc-reboot-hardened.yaml "-run1" || true
    one stories/e42-tpm-ledger-key-hardened.yaml "-clear-run1" --set fault=tpm-clear || true
    one stories/e42-tpm-ledger-key-hardened.yaml "-removed-run1" --set fault=tpm-removed || true
    one stories/e32b-hold-release-redfish-hardened.yaml "-run1" || true
    one stories/e40b-metrics-vs-redfish-hardened.yaml "-run1" || true
    one stories/e41b-lane-reset-rediscovery-hardened.yaml "-run1" || true
    # E24b and E39b start further emulated BMCs with the factory password; their hardened run needs a first-login step per satellite and is not done (P09 DEVIATIONS)
    ;;
  series)   # 10 runs of the three-lane story with the bench's lane retries OFF, counting stalls (the stall hunt, timeboxed to 3 attempts)
    bench/run-lane-stall-series.sh "$IMG" "${RUNS:-10}" 0 | tee -a evidence/P09-A1/lane-stall-series.txt
    ;;
  regress-all)   # every other default-image story once; skipped: hardened variants, soak segments, E39b (needs two images) and the stories already run on this image in Stage A, regress-a and the flagship group
    export PHASE=P09-A1-regression
    skip=" e39b-standby-first-update e31e-staged-update-survives-bmc-reboot e42-tpm-ledger-key e32b-hold-release-redfish e40b-metrics-vs-redfish e41b-lane-reset-rediscovery e24b-satellite-restart-and-holds bad-night-in-the-rack flagship-update-under-fire flagship-rack-day e20b-update-one-pass e12-leak-tray e32-hold-release e33-ledger-witness e05d-hold-survives-restart e24-rack-aggregation e25-bmc-failover e26-surge-capping e40-metrics-and-carbon e41-lane-recovery three-lane-failover "
    for f in stories/*.yaml; do st=$(basename $f .yaml); case "$st" in *hardened*|soak-segment*) continue;; esac; case "$skip" in *" $st "*) continue;; esac; one $f "" || true; done
    ;;
  regress-all-hardened)   # the older hardened stories on the hardened image (the Stage A hardened variants ran before)
    export PHASE=P09-A1-regression
    for f in stories/*hardened*.yaml; do st=$(basename $f .yaml); case "$st" in e31e*|e42*|e32b*|e40b*|e41b*) continue;; esac; one $f "" || true; done
    ;;
  regress-a)
    export PHASE=P09-A1-regression
    for st in e20b-update-one-pass e12-leak-tray e32-hold-release e33-ledger-witness e05d-hold-survives-restart e24-rack-aggregation e25-bmc-failover e26-surge-capping e40-metrics-and-carbon e41-lane-recovery three-lane-failover; do one stories/$st.yaml "" || true; done
    ;;
esac
note "GROUP-DONE $GROUP"
