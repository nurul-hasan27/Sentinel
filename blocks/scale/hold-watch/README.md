# Block · scale/hold-watch
Status: prototype · Features: A2 · Since: P09 (deviation 17) · **EMULATED**

## In plain words
Two BMCs work as a pair. Before a planned takeover this block starts watching: about every second it asks whichever BMC is in charge which safety holds are open, and keeps a copy of that BMC's evidence ledger. When the other BMC takes over, it checks that the new BMC's copy of the old ledger has every entry the old one had. At the end (`mode: check`) it says whether the hold was open at every poll, how long no BMC was in charge, and whether any entry was lost.

## What happens inside
A background task polls `/peer/state` of both instances every `interval_s`. For the single instance reporting `role=active` it reads Coordinator `Holds` and `/var/lib/sentinel/ledger.jsonl` (entry hashes) over SSH. On the first change of the active instance it reads the new one's `/var/lib/sentinel/peer-ledger.jsonl` and lists the old active's hashes it lacks. `check` stops the task and asserts: takeover seen, 0 polls where the BMC in charge lacked an expected hold, longest no-active window at most `max_no_active_s` (default 25 s, the E25 takeover limit plus poll slack), 0 missing entries, never two BMCs in charge.

## Honest limits
Two emulated BMCs (QEMU), not real hardware. "Throughout" means at every poll (about 1–2 s apart, plus SSH time), not continuously. During the takeover window no BMC is in charge at all; that window is measured, not hidden. Entries the old BMC wrote after its last poll before it was killed cannot be seen and so cannot be counted as lost. Only ledger entries are compared; Redfish events are not.

## Requires / provides
Requires `peer.pair`; provides `holds.watched`.

## How it is verified
Story E39b (start after the first leak, check at the end); unit tests in `tests/`.
