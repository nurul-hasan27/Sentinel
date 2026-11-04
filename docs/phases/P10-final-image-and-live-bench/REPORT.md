# P10 REPORT: final image and live bench
**Emulated, not real hardware. Status: built as a prototype; closure waits for Nurul's acceptance of the deviations.**

## Plain English
There is now ONE final image pair, built from one commit (tag `p10-src`): `evb-ast2600-p10` and `evb-ast2600-p10-hardened`. 53 stories were rerun on it (37 default, 13 hardened, 3 dropped), 59 saved runs, all checked by a recomputing script (0 problems). The other 50 stories are carried from the older image s17 and are labelled that way. On the cloud VM, 15 of 100 stories run live; the other 85 are replay-only because the VM lacks helper emulators. Run records are organised in `evidence/P10/` for your UI redesign (`docs/DATA-GUIDE-v2.md`).

## Limits (say these in the video/to the manager)
- No real hardware result. I²C stall cause not found. CVE exploitability unconfirmed.
- Ledger memory fix: unit tests + Linux memory test only; no new soak.
- 50 stories carried from s17, not rerun (some touch the Coordinator ledger path that changed).
- Hardened image: 13 stories; 3 flagships run on the default image only.
- e24b passed 1 of 4 attempts (timing on a loaded Mac).
- Replay site still uses the P09 curated bundles, not p10 runs; no API v2.
- Live bench tested over an SSH tunnel only; HTTPS, DNS name and the VM-off drill are your steps.
- Cost: ~20+ VM hours (~$3.8+, estimate) vs plan $1.5-2; VM was left running idle.

## Deviations needing your decision
PLAN Amendment 2 (items 1-4). Also Amendment 1 was added after approval without refreshing the approval marker.
