# ADR 0052 · Hardware validation kit: a checklist plus a script that refuses hardware claims
Date: 2026-10-31 · Phase: P09 Stage C · Status: accepted (prepared; emulator dry run only)

## Context
There is no real board. Nurul wants a kit ready for one, without any claim of hardware validation.

## Decision
- `hwkit/sentinel_hwkit.py` runs from a laptop over SSH and Redfish. It reuses the soak recorder (`blocks/observe/soak-record`) and the OpenMetrics reference parser. It does not reuse openbmc-test-automation's `test_ac_cycles`: that needs its own framework and a PDU library; the kit takes the person's off/on commands instead (reuse register note).
- Every result carries a kind: `emulator-dry-run` or `unverified-target`; `hardware_claim` is only filled when it is not a dry run, not loopback, no emulator sign, and board, operator and serial are all given, and then it reads "claimed by the operator; not proven by the kit".
- Skipped, not-run and not-available steps are shown as such, never as PASS.

## Finding
In the dry run, the booted QEMU BMC shows the same device-tree name as a real AST2600 EVB and nothing named "qemu" in dmesg: software on the BMC cannot tell the two apart. So the refusal relies on the dry-run flag, a loopback target and the person's declaration, plus a human checklist (serial, photo).

## Alternatives
Auto-detect emulators by timing or CPU flags: unreliable, and a false "this is real" is the one error that matters.

## Consequences
A remote emulator (for example on a VM) would pass the checks without a `--dry-run` flag if someone lies about the board; the checklist and the human sign-off carry that risk. Redfish-Service-Validator is not installed here, so that step was not run even in the dry run.
