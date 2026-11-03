# ADR 0056 · The Coordinator keeps a summary of the ledger in memory, not every line
Date: 2026-10-31 · Phase: P09 amendment 1 · Status: accepted (Nurul approved option (a) in chat, 2026-10-31) · prototype, emulated

## Context
The 24 h soak showed the Coordinator's start size growing from 1949 to 4957 kB over 120 boots (ADR 0050, DEVIATIONS 20). Evidence (amendment 1, section 2): start size against ledger length is a straight line at 1.395 kB per entry (R² 0.998); the real `Ledger` class holds about 1.36 kB per loaded entry (measured with 10,583 real entries). The Ledger kept every parsed entry in a `std::vector<LedgerEntry>` plus a vector of leaf hashes.

## Decision
Keep the file format (ADR 0012) exactly. In memory keep only: length, head hash, the RFC 9162 compact range ("frontier", about log2(n) hashes), and the file position of every 64th line. Old lines are read from the file when asked (`read`, `forEach`); each line read is re-checked (own hash, link to the line before, and the head when the last line is read), so a file edited after start-up is refused, not served. `root(n)` for n below the size streams the first n lines through the same frontier code.

## Alternatives
- (b) Rotate files with a signed checkpoint: bounds the file too, but changes the format, the Python verifier, the witness and the peer copy, and deletes evidence from the BMC. Deferred as its own amendment if flash space becomes a problem.
- (c) Cap an in-memory window: restore and `root(n)` need the old entries anyway, so it does not fix the problem alone.

## Consequences
- Measured on the Mac, real entries: 2,000 entries cost 1,168 B of heap (before: 2,726,544 B); the unit test fails if 5,000 entries cost 16 kB more than 100.
- Start-up still reads and verifies the whole file (time grows with it, as before). The file still grows (about 0.5 kB per line).
- `Ledger::entries()` is gone; tests use `allEntries()` (read back through the checks). Nothing else changed: verifier, witness, peer, exporter and stories read the same file.
- Not covered: the peer daemon's own in-memory copy of the ledger (not measured), the other soak findings (spdmd, Logging, journald, rsyslog).
- Acceptance on the image is still open: shortened soak at the unchanged 5 % limit (amendment section 6).
