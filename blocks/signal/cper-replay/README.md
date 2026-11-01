# Block · signal/cper-replay
Status: built (proven live in E01–E03, 2026-10-20) · Features: S3, S4, S5 · Since: P02

## In plain words
The emulated accelerator sends a standard hardware-error report to the BMC and waits for confirmation; if the cable fails it retries and switches to the other cable. Like a smoke detector calling the night guard, then dialling the second line.

## What happens inside
1. emu-gpu → lane: CPER record (UEFI Appendix N; AMD GPU non-standard section from the public `amd_cper.h`) inside a PLDM PlatformEventMessage, class 0x07, cut into 64-byte MCTP packets (probe: wire; decoded fields with byte ranges)
2. BMC → emu-gpu: PLDM response (probe: wire)
3. No answer → retry → switch lane → resend (probe: emulator, lane manager decisions)

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| record | hbm_uncorrectable/pcie_aer/cache_corrected | hbm_uncorrectable | Which sample incident |
| count | integer | 1 | How many reports |
| rate_hz | number | 0 | Pace (0 = as fast as possible) |

## Requires / provides
Requires `device.accelerator`; provides `cper.sent`. Outputs: sent, acked, unconfirmed (no acknowledgement seen; NOT the same as lost, see signal/cper-stored), switched, active_lane, attempts, switch_ms.

## Engineering detail
`emulators/accelerator/cper.py` builds records (decoded and cross-checked with libcper); `lanemanager.py` implements retry/switch; switch time = first unanswered send → first acknowledgement on the new lane.

## Reused vs new code
Reuses UEFI CPER layout, public AMD header layouts, libcper (oracle), PLDM DSP0248. New: builder, decoder, lane manager.

## How it is verified
pytest: framing, fragmentation, CPER vs libcper, tshark header cross-check, failover (zero lost, duplicates counted). Live: pending.

With `traffic_within_s` (P09 deviation 15, used by E41/E41b with 60 s) it also asserts the time from the last `fault/restore-lane` to the first acknowledged report: the report has to reach the BMC and be answered, so the time includes any re-setup the BMC needs.

## Known limits
Duplicates are possible (BMC got the report but the acknowledgement was lost) and are counted in `cper-stored`. AMD sample values are synthetic.

## History
libcper caught a binary-vs-BCD timestamp bug (LOG T3).
