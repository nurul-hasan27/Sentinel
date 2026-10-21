#!/bin/bash
cd /Users/nurulhasan/Developer/Sentinel; S=/tmp/p06-final2-summary.txt; : > $S
ln -sf evb-ast2600-p05.static.mtd bench/.cache/current.mtd
run() { phase=$1; story=$2; suf=${3:-}; if PHASE=$phase EVID_SUFFIX=$suf SENTINEL_SETS="${4:-}" bench/run-story-evidence.sh stories/$story.yaml > /tmp/p06b-run-$story$suf.log 2>&1; then echo "PASS $phase $story$suf" >> $S; else echo "FAIL $phase $story$suf $(tail -n 1 /tmp/p06b-run-$story$suf.log | cut -c1-140)" >> $S; fi; }
run P06 e18-bad-image-hardened
.venv/bin/python bench/sse-restart-loop.py 10 evidence/P06/sse-restart-after-fix.jsonl > /tmp/sse-fixed.log 2>&1; tail -n 1 /tmp/sse-fixed.log >> $S
for r in 1 2 3; do run P06-e01-timeout e01-lane-a -t1-r$r "--set ack_timeout=1.0"; run P06-e01-timeout e01-lane-a -t2-r$r "--set ack_timeout=2.0"; done
for r in 1 2 3 4 5 6; do run P06-failover three-lane-failover -r$r; done
echo BATCH2-DONE >> $S
