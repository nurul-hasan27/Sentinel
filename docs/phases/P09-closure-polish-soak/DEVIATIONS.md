# P09 · DEVIATIONS (Stage A): where the result differs from PLAN.md

| # | Plan said | What happened | Why |
|---|---|---|---|
| 1 | Ramp-rate limit in power capping | dropped | OEM ramp limit stays a question for hardware (Stage C) |
| 2 | New block `scale/satellite-restart` | composed from `scale/satellite` with `replace_source` | no new block needed |
| 3 | Hold release by a role "different from the one that caused the hold" | two different logged-in users instead | the hold has no role to compare |
| 4 | Rack holds | read-only, through prefixed LogEntries of the satellite | what the aggregator exposes |
| 5 | E24b total time limit 120 s | 300 s | emulated BMCs share one CPU |
| 6 | TPM "signs" the ledger | TPM **seals** the Ed25519 seed (libtpms EdDSA off) | ADR 0046 |
| 7 | I²C stall: fix or documented cause | **cause not found** after 3 attempts; rate about 20 % without the bench repeat (2 of 10), 0 of 10 on the I²C lane alone; bench repeat still recovers | LOG "stall hunt"; a 4th attempt needs Nurul's OK |
| 8 | E39b takeover within 20 s | passes 3/3, but takeover about 18.2 s: thin margin | emulator CPU sharing |
| 9 | Hardened image: all Stage A stories | 6 of 6 single-BMC runs pass; **E24b and E39b not run on hardened** (extra BMCs with factory password) | needs first-login per satellite; P08 had the same limit |
| 10 | Hardened: three runs each | one run each | time; default image has 3 runs each |
| 11 | Serial-lane flake | 1 of 10 series runs showed "no discovery traffic" on serial lane A; not investigated | same mctpd area as 7 |
| 12 | `VERSION_ID` tells images apart | all images say `none`; E39b uses VERSION_ID + md5 prefix of `/usr/bin/sentinel-coordinator` | LOG finding 6 |
