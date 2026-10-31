# P09 · Stage C report (hardware validation kit, emulator dry run)

## In plain words
The kit is ready for a person with a real board: a checklist, a flash-and-restore procedure and a small program that checks the image, the Redfish tree, the power numbers, a short soak and power cuts. I ran it against the emulator only. **Nothing here is a hardware result.** The most useful thing the dry run found: software on the BMC cannot tell QEMU's AST2600 EVB from a real one, so the kit refuses a hardware claim unless a person names the board, themselves and the serial number, and even then it only says "claimed by the operator".

## What was run (emulator, default s17 image)
| Step | Result | Evidence |
|---|---|---|
| preflight | PASS (login, Coordinator present, Redfish 1.17.0, no failed units, clock skew 4 s) | `evidence/P09/hwkit-dryrun/step-preflight.json` |
| redfish-validate | SKIPPED (DMTF validator not installed here; a skip is not a pass) | `evidence/P09/hwkit-dryrun/step-redfish-validate.json` |
| power-diff | NOT AVAILABLE (no power model running; the emulator's power is a model anyway) | `evidence/P09/hwkit-dryrun/step-power-diff.json` |
| soak (2 min) | PASS as a recorder check only; growth not judged below 4 h | `evidence/P09/hwkit-dryrun/step-soak.json` |
| power-cycle x2 (emulator restarts, not real power) | both cycles came back (about 100 s), no failed units, ledger kept its lines | `evidence/P09/hwkit-dryrun/step-power-cycle.json` |
| refusal check: board, operator and serial given, target 127.0.0.1 | claim refused (reason: loopback target) | `evidence/P09/hwkit-refusal/step-preflight.json` |
| unit tests of the refusal rules | 5 passed | `hwkit/tests/test_hwkit.py` |

## Documents
`docs/hardware-kit/README.md`, `CHECKLIST.md`, `FLASH-RESTORE.md`; ADR `docs/adr/0052-hardware-kit.md`; decisions `DECISIONS-2026-10-31.md`; DEVIATIONS 34-36.

## Not shown
Any real hardware; the flash and restore procedure (paper only); Redfish validator run; real power readings; the I²C stall cause; CVE exploitability; the `lrzsz` removal (recipe line only, not built).
