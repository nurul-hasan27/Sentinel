#!/bin/bash
# the P07 final batch: evidence runs from a clean tree (P07 stories, repeats for the 3-of-3 criteria, hardened smoke), then the regression of every older story on the new default image
cd /Users/nurulhasan/Developer/Sentinel; S=/tmp/p07-final-summary.txt; : > $S
ln -sf evb-ast2600-p07.static.mtd bench/.cache/current.mtd
run() { phase=$1; story=$2; suf=${3:-}; if PHASE=$phase EVID_SUFFIX=$suf SENTINEL_SETS="${4:-}" bench/run-story-evidence.sh stories/$story.yaml > /tmp/p07-run-$story$suf.log 2>&1; then echo "PASS $phase $story$suf" >> $S; else echo "FAIL $phase $story$suf $(tail -n 1 /tmp/p07-run-$story$suf.log | cut -c1-140)" >> $S; fi; }
for s in e20b-update-one-pass e20-update-staged e21-update-blocked-by-leak e21b-update-blocked-quarantined e22-corrupt-image e22b-update-bad-firmware e22c-running-bank-heal e23-health-window e23b-heal e23c-dark-time; do run P07 $s; done
for r in 2 3; do run P07 e20b-update-one-pass -r$r; run P07 e23-health-window -r$r; done
for s in e17a-first-login-hardened e17-posture-hardened e18-bad-image-hardened e16b-ipmi-hardened e15b-route-sweep-hardened; do run P07-hardened $s; done
for s in e15-route-sweep e16-ipmi-default-key e17-posture-default e17a-first-login-default e18-bad-image-default e18b-default-unsigned e18c-default-wrongkey e19-cve-watch hello-bmc reboot-check e01-lane-a e04-amd-cper-redfish e05-fatal-drain e05b-corrected-no-hold e05c-hold-blocks-reboot e05d-hold-survives-restart e27-ledger-tamper e27b-ledger-delete e27c-ledger-truncate hbm-error-to-verdict e02-lane-cut hbm-error-cable-cut e03-switch-time three-lane-failover path-switch lane-i2c lane-usb e06-genuine-device e07-stolen-cert e08-tampered-fw e09-unknown-cert e10-two-endpoints e10b-silent-device e11-pqc-device forged-part-refused e12-leak-tray e12b-leak-drip-pan e13-pump-fail e14-leak-during-update bad-night-in-the-rack; do run P07-regression $s; done
echo BATCH-DONE >> $S
