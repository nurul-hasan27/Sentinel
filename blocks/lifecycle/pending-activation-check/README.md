# Block · lifecycle/pending-activation-check
Status: prototype · Features: L2, L4 · Since: P09 · **emulated device and BMC, not real hardware**

## In plain words
A staged update is stored in the device's spare bank and the BMC waits for the moment to switch over. If the BMC reboots in between, it used to forget that it was waiting, and the later switch-over went unchecked (finding F4). Now the BMC keeps a note (a small file) and starts waiting again at boot. This block reads that note and the ledger so a story can prove it.

## What happens inside
Reads `/var/lib/sentinel/packages/pending-activation.json` and counts the ledger entries `update_wait_resumed` (written by `sentinel-update-resume` at boot). Waits up to `wait_s` for the expected state. ADR 0045.

## Honest limits
A root user on the BMC can delete the note; then the old behaviour returns. After a Coordinator restart the count of first approvals is not involved here. Only the staged flow of the P07 device is covered.

## Requires / provides
Requires `bmc.running`; provides `activation.noted`.

## How it is verified
Unit tests in `tests/`; story E31e.
