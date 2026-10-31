# Sentinel hardware kit result

**EMULATOR DRY RUN. NOT A HARDWARE RESULT. Nothing here shows the image works on a real board.**

| Step | Result | Detail |
|---|---|---|
| power-cycle | PASS | {} |
| power-diff | NOT AVAILABLE | {"reason": "no power reading on one side. On real hardware this needs real power sensors on D-Bus; the emulator uses a MODEL, so a pass here says nothing about real power."} |
| preflight | PASS | {"note": "the kit cannot tell QEMU's AST2600 EVB from a real one by looking inside the BMC (dry-run finding), so a passing 'no emulator sign' check is NOT evidence of real hardware"} |
| redfish-validate | SKIPPED | {"reason": "DMTF Redfish-Service-Validator is not installed here (pip install redfish_service_validator). Install it on the laptop that runs the kit; a skipped step is not a pass."} |
| soak | PASS | {"minutes": 2.0, "samples_ok": 4, "note": "short run: a pass here means only that no OOM line and no restart was seen; it says nothing about memory growth"} |

Manual items (flash and restore, photos of the board, serial number, wiring) are in docs/hardware-kit/CHECKLIST.md and are NOT checked by this script.

Rule: a step that was skipped, not run or not available is shown as such and never as PASS.