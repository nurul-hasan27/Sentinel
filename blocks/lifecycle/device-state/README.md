# Block · lifecycle/device-state
Status: built · Features: L1, L2 · Since: P07 · Emulated device

## In plain words
Shows which firmware the accelerator is running, what waits in its spare bank, and the version the BMC itself reads from the device. Two independent views of one fact: the label on the shelf and the stock-keeper's list.

## What happens inside (step by step)
1. Reads the emulated device's bank table (active bank, version in A and in B, pending image).
2. Over SSH on the BMC: `pldmtool base GetTID -m 9` (does it answer?) and `pldmtool fw_update GetFirmwareParameters -m 9` (which version does it report?).

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| expect_version | string | "" | version the device must run |
| expect_pending | string | "" | version waiting in the spare bank, or `none` |
| expect_bmc_version | string | "" | version the BMC must read |
| expect_alive | bool | true | the device must answer the BMC |

## Requires / provides
Requires `device.attached`.

## Engineering detail
`orchestrator/sentinel/lifecycle/common.device_of`; BMC side uses `lifecycle.sh` helpers.

## Reused vs new code
pldmtool reused; the rest is new.

## How it is verified
Used in stories E20, E21, E22, E23.

## Known limits
Emulated device; the BMC view needs the SSH dev channel.

## History
See LOG.md.
