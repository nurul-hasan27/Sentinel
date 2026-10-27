#!/usr/bin/env bash
# run-p08-final.sh — the whole P08 evidence set on the final images s15 / s15-hardened, one group after another (clean tree required).
# Plain English: one unattended command that re-proves everything on the image that is delivered. Progress is in evidence/P08/run-log.txt. Keep the Mac idle while it runs:
# the failover timings are measured and a loaded Mac makes them worse.
cd "$(dirname "$0")/.."
D=evb-ast2600-p08-s15; H=evb-ast2600-p08-s15-hardened
bench/run-p08-evidence.sh $D new
for g in routes permit holds witness regression h1-prepared; do bench/run-p08-evidence.sh $D $g; done
bench/run-p08-evidence.sh $H regression-hardened
bench/run-p08-evidence.sh $H hardened
echo FINAL_ALL_DONE
