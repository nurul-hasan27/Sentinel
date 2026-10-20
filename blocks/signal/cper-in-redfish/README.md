# Block · signal/cper-in-redfish
Status: built · Features: S6, S7 · Since: P03 · Emulated, not real hardware

## In plain words
Check the error report shows up in Redfish, decoded, with the original kept. Like checking that the incident report in the filing cabinet matches what the detector sent, and that the original page is stapled to it.

## What happens inside (step by step)
1. accelerator → BMC: CPER record sent over MCTP/PLDM (earlier block).
2. BMC phosphor-logging `cper-processor` + our AMD plugin → logging entry with `CPER.Oem.SentinelAmd`.
3. bmcweb → Redfish EventLog entry + CPERRawLog entry.
4. This block: GET EventLog entries, match `CPER.Oem.OpenBMC.header.recordID` to the id sent; compare 8 AMD fields with the independent Python decoder; GET `<RelatedLogEntries>/attachment` and compare SHA-256 with the sent bytes.

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| wait_s | int | 20 | how long to wait for the entry |
| record_id | int | 0 (= latest sent) | which sent record to check |

## Requires / provides
Requires `cper.sent`; provides `redfish.logentry`.

## Engineering detail
Code: `blocks/signal/cper-in-redfish/block.py`, bench helpers in `orchestrator/sentinel/bench.py` (`ssh_event`, `coord_call`, `ledger_lines`). Coordinator D-Bus: `xyz.openbmc_project.Sentinel.Coordinator1`.

## Reused vs new code
bmcweb LogEntry (Gerrit 93952, carried as patch); decoder parity with `daemons/sentinel-cper-amd`. New: the check itself.

## How it is verified
E04 story; Python decoder vs C++ plugin parity test (`test_amd_decode_parity.py`); the attachment hash equals the hash of the bytes the accelerator emulator sent.

## Known limits
Emulated accelerator only. Compares one record; Sections[0] only.

## History
See `docs/phases/P03-error-intelligence/LOG.md`.
