# P09 · Stage C report (hardware validation kit, emulator dry run)

## In plain words
The kit is ready for a person with a real board: a checklist, a flash-and-restore procedure and a small program that checks the image, the Redfish tree, the power numbers, a short soak and power cuts. I ran it against the emulator only. **Nothing here is a hardware result.** The most useful thing the dry run found: software on the BMC cannot tell QEMU's AST2600 EVB from a real one, so the kit refuses a hardware claim unless a person names the board, themselves and the serial number, and even then it only says "claimed by the operator".

## What was run (emulator, default s17 image)
| Step | Result | Evidence |
|---|---|---|
| preflight | PASS (login, Coordinator present, Redfish 1.17.0, no failed units, clock skew 2 s). The device tree says `aspeed,ast2600-evb` and the boot log has no "qemu": saved in the step file | `evidence/P09/hwkit-dryrun/step-preflight.json` |
| redfish-validate | SKIPPED (DMTF validator not installed here; a skip is not a pass) | `evidence/P09/hwkit-dryrun/step-redfish-validate.json` |
| power-diff | NOT AVAILABLE (no power model running; the emulator's power is a model anyway) | `evidence/P09/hwkit-dryrun/step-power-diff.json` |
| soak (2 min) | PASS means only: no out-of-memory line, no service restart in 4 samples over 2 min. Growth NOT judged (needs boots of 4 h or more). An earlier version of the kit had a timestamp bug here, found by the review and fixed | `evidence/P09/hwkit-dryrun/step-soak.json` |
| power-cycle x2 (the commands are `bench/qemu-local.sh down` and `up`: emulator restarts, not real power) | exit codes 0, the boot id changed both times, back in 76 s and 75 s, no failed units, ledger kept its 5 lines | `evidence/P09/hwkit-dryrun/step-power-cycle.json` |
| refusal check: `--board "Fake Board" --operator Nurul --serial 123`, target 127.0.0.1, no `--dry-run` | claim refused (reason: loopback target); the arguments are saved in the step file | `evidence/P09/hwkit-refusal/step-preflight.json` |
| unit tests of the refusal rules | 7 passed (run `pytest hwkit/tests`; also part of `make test`) | `hwkit/tests/test_hwkit.py` |

## Documents
`docs/hardware-kit/README.md`, `CHECKLIST.md`, `FLASH-RESTORE.md`; ADR `docs/adr/0052-hardware-kit.md`; decisions `DECISIONS-2026-10-31.md`; DEVIATIONS 34-36.

## Not shown
Any real hardware; the flash and restore procedure (paper only); Redfish validator run; real power readings; the I²C stall cause; CVE exploitability; the `lrzsz` removal (recipe line only, not built).

## Review fixes (independent verifier, 2026-10-31)
Soak timestamps and pass rule, power-cycle checks (command exit codes, boot id change, at least one cycle), mixed dry-run/real steps now give no claim, step files record target and flags, device-tree evidence saved. Not fixed: the power-diff comparison was never exercised (DEVIATIONS 37).

## Update 2026-11-02
The SKIPPED (redfish-validate) and NOT AVAILABLE (power-diff) rows above are the first dry run and stay as written. A later full dry run, `evidence/P09/deviations/track-C/37/hwkit-full-dryrun`, ran both on the emulator: power-diff COMPARED (600 W against 600 W, a model, not a sensor) and the DMTF Redfish-Service-Validator RAN against bmcweb on the emulated board (not checked on a stock image): 7,025 passed, 446 warnings, 4 failed, 6,373 not tested; the kit marks that step FAIL and the 4 failures are not fixed. The console now shows this full dry run, with the first one kept as the earlier dry run. Still no hardware result.
