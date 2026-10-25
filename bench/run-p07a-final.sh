#!/usr/bin/env bash
# run-p07a-final.sh — the whole P07a evidence set on the final images s10 / s10-hardened, one group after another (clean tree required).
# Plain English: one unattended command that re-proves everything on the image that is delivered. Progress is in evidence/P07a/run-log.txt.
cd "$(dirname "$0")/.."
D=evb-ast2600-p07a-s10; H=evb-ast2600-p07a-s10-hardened
for g in routes permit holds witness recover regression h1-classic h1-prepared h1-recover; do bench/run-p07a-evidence.sh $D $g; done
bench/run-p07a-evidence.sh $H regression-hardened
bench/run-p07a-evidence.sh $H hardened
echo FINAL_ALL_DONE
