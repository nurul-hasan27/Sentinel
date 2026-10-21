#!/bin/bash
# the P06 final batch: evidence runs from a clean tree, E01 timeout data, SSE-after-restart loop, then the fuzz runs (Mac otherwise idle)
cd /Users/nurulhasan/Developer/Sentinel; S=/tmp/p06-final-summary.txt; : > $S
ln -sf evb-ast2600-p05.static.mtd bench/.cache/current.mtd
run() { phase=$1; story=$2; suf=${3:-}; if PHASE=$phase EVID_SUFFIX=$suf SENTINEL_SETS="${4:-}" bench/run-story-evidence.sh stories/$story.yaml > /tmp/p06-run-$story$suf.log 2>&1; then echo "PASS $phase $story$suf" >> $S; else echo "FAIL $phase $story$suf $(tail -n 1 /tmp/p06-run-$story$suf.log | cut -c1-140)" >> $S; fi; }
for s in e15-route-sweep e15b-route-sweep-hardened e16-ipmi-default-key e16b-ipmi-hardened e17-posture-default e17-posture-hardened e17a-first-login-default e17a-first-login-hardened e18-bad-image-default e18b-default-unsigned e18c-default-wrongkey e18-bad-image-hardened e19-cve-watch; do run P06 $s; done
for s in hello-bmc reboot-check e01-lane-a e04-amd-cper-redfish e05-fatal-drain e05b-corrected-no-hold e05c-hold-blocks-reboot e05d-hold-survives-restart e27-ledger-tamper e27b-ledger-delete e27c-ledger-truncate hbm-error-to-verdict e02-lane-cut hbm-error-cable-cut e03-switch-time three-lane-failover path-switch lane-i2c lane-usb e06-genuine-device e07-stolen-cert e08-tampered-fw e09-unknown-cert e10-two-endpoints e10b-silent-device e11-pqc-device forged-part-refused e12-leak-tray e12b-leak-drip-pan e13-pump-fail e14-leak-during-update bad-night-in-the-rack; do run P06-regression $s; done
for r in 1 2 3; do run P06-e01-timeout e01-lane-a -t1-r$r "--set ack_timeout=1.0"; run P06-e01-timeout e01-lane-a -t2-r$r "--set ack_timeout=2.0"; done
echo "SSE loop starting" >> $S; .venv/bin/python bench/sse-restart-loop.py 10 > /tmp/p06-sse-loop.log 2>&1; echo "$(tail -n 1 /tmp/p06-sse-loop.log)" >> $S
bench/fuzz/run-fuzz.sh 1800 >> $S 2>&1
echo BATCH-DONE >> $S
