# P07h REPORT · Hitless update research (closed 2026-11-03 as a prototype)
**Plain English.** We asked whether firmware can be updated with no interruption. Answer from sources and from tests in the emulator: **no, but the interruption can be made bounded, checked and safe.** Accelerator: silent a declared 3.0 s, and the BMC now confirms it came back (about 6.3 s) instead of assuming. BMC: a prepared restart keeps the host and rack safe even though the BMC stays dark about 2.6 to 3.4 minutes; a peer BMC takes over in about 18 s and keeps the records. Nothing was tested on real hardware.

**What we contributed.** An independent test of four open, unreviewed OpenBMC pldm changes (Gerrit 96364-96367, self-contained activation) with numbers; the finding that they overlap with change 93800; the observation that stock pldmd never checks the device returned (0 of 3 runs) while the series does (8 of 8); a failure case (device silent 40 s) caught and recorded 3/3 with one small rule on our side; a cable-cut test (3/3). Not a new mechanism: R1 found every precedent has a pause.

**Where to read.** Brief: docs/research/hitless/09-brief.md · verdicts 07 · design 08 · numbers 06 · experiments 05 · ranking 04 + ADR 0055 · checks docs/phases/P07h-hitless-research/VERIFY.md (independent verifier included).

**Honest limits.** Emulated device and rack. Several sets have 3 runs, not 5. Only the device plane was measured with the common method. Rollback after the failure case and A2/A4/A7 were not run; no "dark time compare" story. The pldm series is unmerged and needs pldm dfb79e8; code lives on branch p07h-r3-pldm-series, not main. Posting anything upstream is Nurul's step. 

**Cost and effort.** VM about 2.7 h (~$0.5, including ~0.5 h lost to a session ending mid-transfer). make test 696 passed; console Playwright 32 passed.
