# Sentinel hardware validation kit (P09 Stage C)

**Status: prepared and dry-run on the EMULATOR only. No result in this folder, in `evidence/P09/hwkit-dryrun/` (earlier dry run) or in `evidence/P09/deviations/track-C/37/hwkit-full-dryrun/` (full dry run with power model and DMTF validator) is a real-hardware result. Criterion 6 (real hardware) is still "Not started".**

## In plain words
This is a checklist plus a small program. A person with a real BMC board runs it from a laptop. It checks the same things we checked in the emulator: is it the image we think, does the Redfish tree validate, do the power readings agree, does it stay up for a while, does it survive power being cut. It writes a report. It will not call a result "real hardware" on its own.

## The most important finding of the dry run
Software on the BMC **cannot tell** QEMU's AST2600 EVB from a real one: the device-tree name is identical and the boot log has no "qemu" (`evidence/P09/hwkit-dryrun/step-preflight.json`). So the kit never decides "this is hardware". It refuses the claim when it is a dry run, when the target is `127.0.0.1`, or when the person did not give the board name, their own name and the serial number. Even then the report says "claimed by the operator; not proven by the kit". The real proof is human: the serial number and a photo in the checklist, and a physical power cut (a person-controlled PDU or plug).

## What the kit checks
| Command | What | Needs |
|---|---|---|
| `preflight` | login, image fingerprint (`--expect-md5`), Redfish answers, failed units, clock, hardware-claim rule | SSH + Redfish |
| `redfish-validate` | DMTF Redfish-Service-Validator on the laptop | `pip install redfish_service_validator`; otherwise SKIPPED (never a pass) |
| `power-diff` | monitoring page vs Redfish `PowerWatts` within 5 % | real power sensors on D-Bus; the emulator only has a MODEL, so here it is "NOT AVAILABLE" unless the power-model story ran |
| `soak --minutes N` | the same recorder as the 24 h soak; growth is judged only from 4 h up | time |
| `power-cycle --cycles N --off-cmd .. --on-cmd ..` | cuts power through YOUR commands, times the return, checks failed units and that the evidence ledger kept its lines | a switchable PDU or plug |
| `report` / `all` | writes `REPORT.md` and `result.json` | |

## How to run (dry run on the Mac, as done for the evidence)
```bash
bench/qemu-local.sh up        # wait ~3 minutes for the BMC
HWKIT_PASSWORD=0penBmc .venv/bin/python hwkit/sentinel_hwkit.py all --target 127.0.0.1 --ssh-port 2222 --https-port 2443 \
  --dry-run --minutes 2 --cycles 2 --off-cmd "bench/qemu-local.sh down" --on-cmd "bench/qemu-local.sh up"
```
## How to run on a real board
Follow `docs/hardware-kit/CHECKLIST.md` and `docs/hardware-kit/FLASH-RESTORE.md` first. Then run without `--dry-run`, with `--board`, `--operator`, `--serial`, your PDU commands, and the password in `HWKIT_PASSWORD` (the kit never stores it). Change the BMC's default password first; the dev password in `bench/dev-credentials.yaml` is for the emulator only.

## What a pass does NOT mean
Passing here does not show: the I²C lane stall is fixed (cause unknown), the accelerator and TPM paths work (the board needs real devices), or that any CVE is or is not exploitable (reachability untested). The AST2600 EVB is quote-only hardware; a used AST2500 board tests the process but not our exact image (PLAN section 3).

Files: `hwkit/sentinel_hwkit.py`, `hwkit/tests/test_hwkit.py`, ADR `docs/adr/0052-hardware-kit.md`. Clean room: public tools only (DMTF validator, openbmc-test-automation ideas, OpenMetrics parser).
