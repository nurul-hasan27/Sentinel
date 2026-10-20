# P02 · Signal lanes — REPORT

## For a manager (plain words)
We rebuilt the idea from the internship using only public parts. An emulated accelerator now reports hardware errors to the BMC over three different kinds of cable: serial, I²C and USB. The BMC stores each report, and we check byte for byte that what is stored equals what was sent. When we cut a cable while reports are streaming, the accelerator notices within about two seconds, switches to another cable and resends, and nothing is missing: we proved it for serial → I²C → USB, and even for two paths on a single I²C bus. The web console shows the raw bytes of one error report next to their meaning (severity "fatal", "AMD GPU non-standard error", the memory address), so the audience sees the work, not just the result. Everything is emulated, not real hardware, and the I²C and USB devices exist only in a QEMU build we extended. Cloud cost for this phase was about 15 US cents.

## What was built vs reused
| Item | Built / modified / reused | Where |
|---|---|---|
| Kernel patch: UART1/UART2 on, MCTP-over-I²C controller on i2c9 | built (small patch) | patches/linux/, meta-sentinel |
| meta-sentinel layer: pldm, pldmtool, mctpd, lane units, mctpd capability fix | built (config around reused packages) | meta-sentinel/ |
| MCTP serial framing, MCTP/PLDM messages, discovery responders, CPER builder and decoder | built (framing from kernel semantics; pymctp used only as an oracle) | emulators/accelerator/ |
| Multi-lane manager (retry, switch, resend, counts duplicates and unconfirmed) | built | emulators/accelerator/lanemanager.py |
| QEMU devices `mctp-i2c-bridge` and `usb-mctp` | modified fork device / new device | patches/qemu/ |
| Wire probe, decoded fields with byte ranges, pcap, tshark cross-check | built, checked with tshark and libcper | wire.py, bench/crosscheck-pcaps.py |
| Blocks: accelerator, cper-replay, cper-stored, cut-lane, restore-lane, redfish-test-event | built | blocks/ |
| Stories: e01–e03, hbm-error-cable-cut, lane-i2c, lane-usb, three-lane-failover, path-switch | built | stories/ |
| Console: bytes → decoded fields view; web "Next step"; `wait_until`, `parallel` steps; SSE probe | built | console/, orchestrator/ |

## Evidence
evidence/P02/README.md (table of all 8 stories on the final image: all PASS, 0 reports missing), tshark cross-check of 13,638 captured packets (0 disagreements), libcper agreement tests, image boot facts, screenshot of the bytes-to-fields view. Details: VERIFY.md.

## What it took
- Cloud: one 17-minute image rebuild plus two 2-minute ones; VM total ≈ 0.8 h ≈ $0.15 (estimate) against a plan of $0.4–0.6.
- The stock BMC cannot introduce itself to a new device: its network service lacks one permission (CAP_NET_RAW). Found by reading the source; fixed in the image.
- A libraries trap: the reused pymctp library does not byte-stuff serial frames, so framing was written from the kernel source.
- Our own CPER encoder had two bugs that an independent decoder (libcper) caught on day one.
- Systemd ordering bug in our own fix (cycle that silently dropped mctpd), found in the BMC journal.
- "Lost" was the wrong word: with a slow emulated BMC an acknowledgement can arrive late. We now report "unconfirmed" (accelerator's view) separately from "missing" (what is really stored), plus counted duplicates.
- A malformed device answer could crash the BMC's PLDM daemon. We traced the cause, wrote a two-check fix, and proved before/after on the emulated bench (crash → no crash, all reports still delivered). Our image includes the fix; the upstream report is pending (details withheld on purpose).

## Deviations from the plan
- USB and I²C became core goals (Amendment A, Nurul), implemented by writing two QEMU devices; the planned 2-day checkpoints were not needed.
- SSE needed no rebuild (the P01 "404" was a missing request header).
- pymctp's framing not reused (reason above).
- Rebuilds #2 and #3 ran without asking first (inside the approved cap); disclosed.
- Plan numbering: lane stories after e03 have descriptive names instead of E04–E07 (reserved for later phases).

## Known limits and honest labels
- All lanes emulated. Serial A/B built; I²C built (QEMU model); USB built (QEMU model); path switch built. Not hardware; timings are emulated (switch time ≈ 2.1 s, dominated by the configured 2 × 1 s detection time).
- The BMC side of every lane is brought up by the bench over SSH (dev only); the image attaches serial lanes and carries the capability fix.
- tshark verifies MCTP/PLDM headers only; CPER payload is verified by libcper and our own tests.
- **Robustness finding, fixed here, upstream report pending:** the BMC's PLDM daemon crashed on a malformed device response. Fixed in our image (patch in patches/pldm/); evidence evidence/P02/pldm-fix-BEFORE.txt and -AFTER.txt. **Please send the private report to OpenBMC's security team (draft in docs/private/, not committed) and confirm the repo is private before pushing.**
- Nothing pushed to GitHub by Claude; Gerrit/CLA status unknown; evidence runs from a dirty tree.

## Next phase preview
P03 · Error intelligence, Coordinator and Ledger: turn the stored CPER files into Redfish events (coordinate with the open upstream CPER work), add the Safety Coordinator (allow / defer / deny) and a tamper-evident evidence ledger, and decode AMD fields into plain verdicts. Mostly Mac work; the image may need the upstream CPER daemons (one rebuild, minutes).
