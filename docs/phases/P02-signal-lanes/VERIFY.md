# P02 · VERIFY

Build: see `git log` (P02 commits) · Image sha256 b46feb4218026dc60db0ee744f4bed4b…(full in evidence/P02/README.md) · Date: 2026-10-20

| # | Check (PLAN §7) | Command | Result | Evidence |
|---|---|---|---|---|
| 1 | Image | build logs + boot | PASS: ttyS0/ttyS1 present, mctpd and pldmd running, `mctpserial0/1`, `mctpi2c9`, `mctpusb0` exist; image 64 MiB; rebuilds: #1 17 min, #2 1 min 47 s, #3 1 min 38 s | evidence/P02/image-build.txt, image-p02c.manifest, LOG T7, T16 |
| 2 | E01 | `bench/run-story-evidence.sh stories/e01-lane-a.yaml` | PASS: 1,000 sent, 1,000 stored & matching, 0 missing (duplicates counted) | evidence/P02/final/e01-lane-a/ |
| 3 | E02 | stories/e02-lane-cut.yaml | PASS: lane cut mid-stream, switched, 300/300 stored, 0 missing | evidence/P02/final/e02-lane-cut/ |
| 4 | E03 | stories/e03-switch-time.yaml | PASS: 10 cuts, switch time 2,081–2,475 ms, median 2,090 ms; 11/11 stored | evidence/P02/final/e03-switch-time/switch-time-stats.txt |
| 5 | Lane checks (Amendment A) | stories e04 (I²C), e05 (USB) | PASS: 200/200 stored each | evidence/P02/final/e04…, e05… |
| 6 | Three-lane failover | stories/e06-three-lane-failover.yaml | PASS: serial→I²C→USB after two cuts, 30/30 stored | evidence/P02/final/e06… |
| 7 | Path failover (Amendment A) | stories/e07-path-switch.yaml | PASS: two endpoints on one I²C bus, switched, 20/20 stored | evidence/P02/final/e07… |
| 8 | Decoder vs tshark | `pytest emulators/accelerator/tests/test_wire_tshark.py` | PASS (scope: MCTP + PLDM headers, 21+ packets; tshark cannot decode CPER class 0x07 or serial framing: documented) | evidence/P02/tshark-crosscheck-tests.txt, ADR 0009 |
| 9 | CPER vs libcper | `pytest test_cper.py` with `LIBCPER_CONVERT` | PASS: header and PCIe fields agree; AMD section unknown to libcper (documented gap) | evidence/P02/cper-oracle-tests.txt, ADR 0008 |
| 10 | Honesty | pytest + Playwright | PASS: all events carry a probe; lane blocks labelled; emulated banner; "unconfirmed" kept separate from "missing" | tests, LOG |
| 11 | Cost | docs/COST-LEDGER.md | PASS: VM total for P02 ≈ 1.3 h ≈ $0.25 (estimate) vs plan $0.4–0.6, cap $1.2 | COST-LEDGER.md |

Tests: `make test` → 77 passed, 1 skipped; Playwright 9 passed (8 fixture-backed incl. P02 flagship bytes-to-fields view, 1 live-vs-replay).

## Known gaps (stated, not hidden)
- All lanes are emulated. I²C and USB lanes depend on two QEMU devices we wrote and that exist only in our patched build of the OpenBMC QEMU fork; they are not upstream.
- Switch time is dominated by the configured detection time (1 s × 2 tries) and measured on an emulated BMC; it is not a hardware figure.
- The BMC occasionally answers late (emulated CPU), causing "unconfirmed" reports and counted duplicates; no report was ever missing.
- The BMC side of the I²C and USB lanes is brought up by the bench over SSH (SetupEndpoint); the image only auto-starts the serial lanes.
- tshark cannot decode PLDM CPER events or MCTP-serial framing; those layers are verified by other oracles (libcper, kernel semantics, pymctp FCS).
- Security finding: pldmd crashes (SEGV) on a zero-length GetPDR response. **Not yet reported upstream; repo is private; Nurul to report via OpenBMC's security process before it goes public.**
- Nothing is pushed to GitHub by Claude; Gerrit/CLA status still unknown.

## Verifier subagent review
(pending)
