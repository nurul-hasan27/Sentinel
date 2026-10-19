# Block · signal/cper-stored
Status: prototype (becomes built after the live E01–E03 runs pass) · Features: S3 · Since: P02

## In plain words
Looks inside the BMC and checks that every error report we sent is there, byte for byte. Like asking the guard to show the logbook and checking each entry.

## What happens inside
1. operator → BMC (SSH, dev only): list `/var/cper` and sha256 each file (probe: ssh)
2. Compare with the hash of every record sent; report missing and duplicates

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| within_s | integer | 15 | How long to wait for files to appear |
| allow_duplicates | bool | true | Treat duplicates as acceptable |

## Requires / provides
Requires `cper.sent`; provides `cper.stored`. Outputs: sent_unique, stored_files, stored_unique_matching, missing, duplicates.

## Engineering detail
pldmd platform-mc writes each CPER event to `/var/cper/cper-XXXXXX`. We stop at the file; decoding into Redfish is P03 (upstream chain in flight).

## Reused vs new code
Reuses pldmd's file output and busybox sha256sum. New: the check.

## How it is verified
Live E01–E03 (pending); unit logic exercised through the story validator.

## Known limits
Needs SSH into the emulated BMC (dev credentials, localhost only). Does not prove the data is processed or exposed via Redfish (P03).

## History
—
