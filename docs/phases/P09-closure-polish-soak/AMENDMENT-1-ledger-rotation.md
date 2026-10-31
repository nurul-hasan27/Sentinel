# P09 Amendment 1 · Ledger memory fix (P09-F1 "ledger rotation")

Status: **APPROVED by Nurul in chat on 2026-10-31: option (a), with the stated defaults for the open questions (60-cycle soak + 1 h idle, peer daemon left out, VM may be woken ~1.5 h, name kept).** The approve script has no amendment mode (it answered "No PLAN.md found for P09-A1"), so this line is the record; no `APPROVED*` file was created by Claude. The plan text below is as proposed.
Date: 2026-10-31 · Phase: P09 (closure) · Follows: DEVIATIONS 20 (soak growth check failed), accepted as a documented finding.
Clean room: only our own code and public specs (RFC 9162, C2SP signed-note). No new external source.

## 1. In plain words

**The problem.** The Coordinator is the BMC program that keeps the evidence ledger (the black box of every event, decision and hold). Every time it starts, it reads the *whole* ledger file into memory and keeps every line there, with all its details. The ledger never shrinks, so every restart makes the program a little bigger. In the 24 h soak the Coordinator went from 1949 kB at the first boot to 4957 kB at boot 120 (+154 %). Our rule says growth must stay under 5 %.

**What I could prove today, without a VM.**
- *Proven by measurement on the Mac, using the real `Ledger` code and 10,583 real ledger entries from the 675 saved run bundles:* holding one entry in memory costs about **1.36 kB** (500 entries: 1416 B each; 1000: 1341 B; 2000: 1363 B). The same entries take only about 0.5 kB per line on disk, so memory is ~2.6 times the file.
- *Proven from the saved soak data:* the soak's own result file records the ledger index in every cycle (it ended at about 2,020 entries, ~17 new entries per cycle). Plotting the Coordinator's start size at each of the 120 boots against the ledger length at that time gives a straight line: **1.395 kB per entry, fit quality R² = 0.998**, line starts at 1995 kB (the observed first boot was 1949 kB with a nearly empty ledger). The memory cost seen on the BMC (1.395) and the one measured on the Mac (1.36) agree within 3 %. The Coordinator did not grow at all in the 5 h idle boot (0.0 %), so it is "grows by what it loads", not a leak.
- *Still from code, not proven by an experiment:* that nothing *else* in the Coordinator grows. The fix test below (a rerun of the soak with the same limit) is what settles it. Until then the cause is "very strongly supported", not "proven". The other soak findings (spdmd +37 %, Logging +45 %, journald, rsyslog) are **not** touched by this amendment.

**What I propose.** The smallest safe change: keep the ledger file exactly as it is (same lines, same hashes, same signatures, same indexes), but stop keeping every line's contents in memory. The Coordinator keeps only a tiny summary (about 11 fingerprints, plus one position marker for every 64 lines) and reads old lines from the file only when someone asks (the off-box witness, a startup scan). Memory then stays roughly flat however long the ledger gets. Because the file format does not change, the independent checker (`ledger_verify.py`), the witness, the peer copy, the stories and the exporter all keep working untouched, and tamper evidence is as strong as before.

**What this does not do.** The file on the BMC still grows (about 1 MB per 2,000 entries). Real file rotation (deleting or archiving old lines) is a bigger change that touches the format, the checker, the witness and the peer. I recommend NOT doing it now and listing it as a separate later item (section 4, option b).

**Cost and time (estimates, not measured).** About 1.5 working days of engineering, one image rebuild on the cloud VM (about 1.5 VM hours, about $0.3 at $0.19/h; the VM is deallocated now), and a shortened soak of about 7 h that runs on the Mac (no cloud charge, as in Stage B). **Total cloud spend about $0.3.** Nothing starts until you approve.

## 2. Evidence summary (what was measured, how to repeat it)

| Claim | Status | How |
|---|---|---|
| Coordinator start size grows linearly with ledger length | **proven from saved data** | `evidence/P09/soak/segment-1-soak.jsonl` (first Coordinator sample per boot, 120 boots) against `segment-1-result.json` `steps[*].outputs.ledger_indexes` (minimum per cycle); least squares: 1.395 kB/entry, intercept 1995 kB, R² 0.998, last ledger length 2,022 |
| One in-memory entry costs about 1.36 kB | **proven by measurement (macOS libc; BMC glibc differs a little)** | scratch program linked to the real `ledger.cpp` + `crypto.cpp`, real bodies from `runs/*/ledger.jsonl` (675 files, 10,583 non-checkpoint entries), heap bytes before/after loading 500 / 1000 / 2000 entries; file size 522 B per line |
| The cause is `entries_` (the whole ledger in a `std::vector<LedgerEntry>`) | **very strongly supported; not yet shown by removing it** | the two numbers above agree; code: `ledger.cpp` constructor pushes every parsed entry, `append()` pushes every new one; the Coordinator does not grow in an idle boot |
| Coordinator grows during one boot as events arrive | **from code** | `append()` also `push_back`s, so a long-running boot with many events grows at the same rate; the soak boots were too short to show it |
| Boot time grows with ledger length | **from code, not measured** | the constructor parses every line and hashes it; this remains true after the fix (it must verify the chain); the fix does not make it slower |

Honest limit: the Mac measurement is the same code, but the BMC (ARM, glibc) allocator differs from macOS. The BMC slope (1.395) is the number that matters, and it matches. The test in section 6 repeats the measurement on the real image.

## 3. What uses the ledger today (this is what bounds the change)

| User | What it needs | Where |
|---|---|---|
| Ledger constructor | verify every line (index, previous hash, own hash) | `ledger.cpp` ctor |
| `Coordinator::restore()` | one pass over all entries to rebuild holds, `maxListIssued_`, used approval nonces, recent CPER events (hold state recovery after a restart) | `coordinator.cpp:11-45` |
| `main.cpp` (key unavailable) | one pass to see if the `ledger-key-unavailable` hold is open | `main.cpp:187` |
| Merkle root `root(n)` / `signedNoteFor(n)` / `checkpoint()` | root over the first `n` leaves, `n` may be less than the size | `ledger.cpp` (keeps `leaves_`, 32 B each plus vector overhead) |
| Witness tick | up to 500 lines starting at the witness's size (normally the last few) | `witness.cpp:58` `ledger.entries()[i]` |
| Tests | `entries()` at about 20 call sites in 8 test files | `daemons/sentinel-coordinator/test/*` |
| Outside readers (no change needed) | whole file read as text: `ledger_verify.py`, `bench.py ledger_lines` (`cat`), exporter, `readLedgerLines` in sentinel-peer, the demo console | file format unchanged |
| Peer copy (`PeerLedgerCopy`) | keeps a **second** full copy of the ledger as JSON in the peer daemon's memory (`entries_` of `json`) | `sentinel-peer/src/peer.cpp:104+`; same growth shape, **not measured** here, see section 7 |

## 4. Options compared

| | (a) Summary in memory, old lines read from the file on demand | (b) Rotate files, signed checkpoint carries the chain forward | (c) Cap the in-memory window (last K entries) |
|---|---|---|---|
| Memory after fix | flat (about 1 kB for the frontier + 0.125 B per entry for the line-position marks; 2,000 entries ≈ 0.3 kB) | flat | flat in the window, but restore and `root(n)` still need all older entries, so it needs (a) anyway |
| File on the BMC | still grows | bounded | still grows |
| File format | **unchanged** | **new**: first line of a new file must carry the previous chain head and the Merkle frontier; new signed "rotation" entry; ADR 0012 amendment | unchanged |
| `ledger_verify.py` | **unchanged** | must learn to start from an anchor and to chain files; witness copy must hold the missing history | unchanged |
| Witness (`emulators/witness`) and peer copy | **unchanged** | peer requires "whole file intact from index 0" and the witness requires lines from its own size: both change | unchanged |
| Tamper evidence | same: constructor still verifies every line; reads re-check each line's hash and links, and the tail read checks the head | weaker unless old files are archived off-box first (rotation deletes evidence from the BMC) | same |
| Stories/tests that `cat` the file and use absolute indexes | **unchanged** | break (indexes in a file no longer start at 0) | unchanged |
| Hold-state recovery | same single pass, but streamed from the file | needs the folded state carried inside the checkpoint (new, security relevant) | needs (a) |
| TPM-sealed key behaviour | unchanged (no change to key code) | unchanged, but a rotation checkpoint must be signed with the key, so it must not run while the key is unavailable | unchanged |
| Size of the change | about 250 lines of C++ in 3 files + test updates | about 800 lines across C++, Python, witness, peer, stories + ADR + re-approval of the format | small, but does not fix the problem alone |
| Risk | low | high | low (but incomplete) |

**Recommendation: (a), in its "frontier + sparse position marks" form** (section 5). It removes the memory growth, changes nothing any other component can see, and leaves (b) available later as its own amendment if flash space becomes a problem. I do not recommend (c) on its own.

## 5. Design of the recommended change (a)

**Ledger keeps in memory** (all O(log n) or smaller):
- `size_`, the head hash (`prev_hash` for the next line), the byte offset of the end of the file;
- the Merkle **frontier**: the roots of the perfect sub-trees that make up the current tree (at most ~log2(n) hashes). RFC 9162 root of the first `size_` leaves = fold of the frontier from right to left with the 0x01 node prefix. This is the standard compact-range technique, so the root is bit-for-bit identical to today's `merkleRoot()`; a test proves it for every n from 1 to 300 against the old function;
- a sparse list of byte offsets, one every 64 entries, to find a line without scanning from the top.

**Ledger no longer keeps** `entries_` or `leaves_`. New API (old `entries()` and `root(n)` signatures retired or reimplemented):
- `forEach(visitor)`: stream every entry from the file, one at a time (used by `restore()` and the key-unavailable scan; memory is one entry);
- `read(from, to)`: returns entries `[from, to)` by seeking to the nearest mark; **re-checks each line's own hash and the link to the line before it, and, when `to == size()`, that the last hash equals the head**; if the file no longer matches what the daemon verified at startup it throws instead of serving the data (so the witness is never fed lines the daemon has not checked);
- `root(n)`: if `n == size()` use the frontier (normal case); if `n < size()` (the witness is catching up) recompute by streaming the first `n` hashes through the same fold, O(n) time and O(log n) memory.
- Constructor: still verifies the whole chain line by line (streaming, constant memory), then builds the frontier and the marks as it goes. Same `throw` on a broken chain. A half-written last line is handled exactly as today (it throws; no behaviour change).

**Coordinator.** `restore()` and the `main.cpp` scan change from `for (e : ledger.entries())` to `ledger.forEach(...)`. The restored state (`holds_`, `usedApprovalNonces_`, `maxListIssued_`, `recent_`) is the same, from the same events, in the same order. `usedApprovalNonces_` still grows by 64 bytes per released hold (a handful per soak), which is far below the 5 % limit; the new test records it.

**Witness client.** `ledger.entries()[i]` becomes one `ledger.read(have, to)`.

**Out of scope on purpose:** file rotation (b); the peer daemon's own in-memory copy (section 7); the other three soak findings; the 5 % limit.

### Files to change (all new/changed under our own tree, nothing in upstream clones)
| File | Change |
|---|---|
| `daemons/sentinel-coordinator/src/ledger.hpp`, `ledger.cpp` | frontier, marks, `forEach`, `read`, new `root`; header comment updated (purpose + plain-English line) |
| `daemons/sentinel-coordinator/src/coordinator.cpp` | `restore()` uses `forEach` |
| `daemons/sentinel-coordinator/src/main.cpp` | key-unavailable scan uses `forEach` |
| `daemons/sentinel-coordinator/src/witness.cpp` | one `read()` call |
| `daemons/sentinel-coordinator/test/*.cpp` (8 files, ~20 call sites) | `entries()` replaced by a small test helper `allEntries(ledger)` built on `read(0, size())` |
| `daemons/sentinel-coordinator/test/ledger_test.cpp` | new tests (below) |
| `daemons/sentinel-coordinator/README.md`/block README | one paragraph: memory is O(log n), file still grows |
| `docs/adr/0052-ledger-memory-bound.md` (new) | why (a), why not (b)/(c), limits |
| `docs/reuse-register.md`, `docs/upstream-status.md`, `docs/phases/P09-closure-polish-soak/{PLAN,LOG,DEVIATIONS,VERIFY}.md` | records |
| `meta-sentinel` | **no recipe edit expected**: the Coordinator recipe builds from `daemons/`; the version bump follows the usual pattern (check at build time) |

Not changed: `ledger_verify.py`, `emulators/witness`, `sentinel-peer`, `sentinel-exporter`, `bench.py`, any story, the keystore code, the file format, ADR 0012.

## 6. Tests and acceptance

**New unit tests (Mac, `make test`, plus the sanitizer build `make cpp-sanitize`):**
1. Frontier root equals the old `merkleRoot()` for every n from 0 to 300, and for 1,000 and 2,047/2,048/2,049.
2. A ledger of 5,000 real-shaped entries reloads with the same head, same size, same root as before the change (golden values written from the *current* code before editing, so the test checks identity of behaviour).
3. Reopen refuses the same tampered files as today (existing `ReopenRefusesATamperedFile` kept) plus: a line edited **after** startup makes `read()` throw; a truncated tail makes `read()` throw; a swapped pair of lines is caught.
4. `read(from, to)` returns byte-identical lines to the old `entries()` for random ranges, across a mark boundary (63/64/65).
5. Hold recovery: build a ledger with holds set, released, inherited, a two-person release (nonces), a `ledger-key-unavailable` hold; restart; `holds_`, nonces, `maxListIssued_`, `recent_` equal the state computed by the old code (golden).
6. Signed note after the change verifies with `ledger_verify.py` (the existing Python round-trip tests, unchanged, must still pass), and `root(n)` for `n < size()` equals the root a witness computed earlier (existing `witness_roundtrip` test).
7. **Memory test:** the heap bytes held by a `Ledger` after loading 100 / 1,000 / 5,000 entries differ by less than 16 kB in total (before the change this is ~6.8 MB). Run on the Mac now and again inside the sanitizer build.
8. Existing suites must stay green: `make test` (594), C++ sanitizers (138), console (20), wire check.

**Acceptance on the real image (the gate that counts):**
- Rebuild the Coordinator into a new image pair (`s18`, `s18-hardened`), run the unchanged evidence regression (the Stage B set: 81 + 39 bundles) and the TPM/hardened stories that touch the ledger key (F4, E24b, E39b, permits, two-person release), and the ledger-verify + witness checks on every bundle.
- **Shortened soak with the same recorder and the SAME 5 % limit:** `blocks/observe/soak-record` unchanged, same assertion ("growth below 5 % across boots and inside the idle boot"), not moved. Plan: **60 update/rollback cycles** (about 1,000 ledger entries, which in the old build meant about +70 % Coordinator start size) plus a 1 h idle tail, **about 7 h**, run on the Mac. The Coordinator line must pass. A pass is "Coordinator start size at the last boot within 5 % of the first". If it fails, I report it; I do not change the limit.
- Before the long run, a 10-minute pre-check on the booted image: add about 2,000 ledger entries with `sentinel-ledger-tool` (clearly labelled test fixture, not demo evidence), restart the Coordinator, compare its size with a fresh start. This costs almost nothing and tells us early whether the 7 h run is worth starting.
- The other daemons' soak numbers (spdmd, Logging, journald, rsyslog) will be reported again in the shortened soak but **are not part of this acceptance** and stay open findings.
- Closure reporting: DEVIATIONS 20 gets an addendum ("Coordinator part closed by A1 on <date>" or "not closed"), REPORT-A1.md in plain words first, with commands and real output pasted into VERIFY.md.

## 7. Risks

| Risk | Likelihood | Handling |
|---|---|---|
| A subtle difference in the Merkle root breaks the witness/verifier on the real image | low | golden-value tests from the old code; Python verifier round trip; the witness regression stories |
| Restore state differs from before (a hold lost or doubled after restart) = safety bug | low, **high impact** | test 5 is a differential test against the old code's result; the existing restart stories (E37/E38/E39, F4, hold recovery) rerun on the new image |
| Reading from the file while the daemon appends (tail of file) | medium | single writer; `read()` only reads up to `size()` bytes it already wrote and fsynced; a short read throws rather than guessing |
| A mid-boot edit of the file by root | accepted | now detected at `read()` time (throw + alarm entry), as well as by the witness |
| Fix works but the soak still shows >5 % from another source inside the Coordinator (e.g. `usedApprovalNonces_`, `recent_`) | low-medium | measured; the pre-check isolates it; reported, not hidden |
| The peer daemon (`PeerLedgerCopy`) keeps a full second copy of the ledger as JSON in RAM | **real, not measured** | not in the soak's scope (it ran no peer); ask in Q3 whether to extend A1 to it. It is the same pattern and the fix is similar but the peer needs its own offset marks |
| Disk growth remains | certain | disclosed; (b) is the follow-up. I did not verify the free flash space on the image |
| Startup time grows with the file (already true) | certain | measure on the image and report; 2,000 lines is small |
| VM wake / sstate cache cold | medium | estimate includes 20 min; announce before waking |

Timebox: 3 attempts per failing item, then report options (project rule).

## 8. Effort and cost (estimates; none measured)

| Step | Time | Where | Cost |
|---|---|---|---|
| Golden tests from the current code, then the change, unit + sanitizer tests | ~1 day | Mac | $0 |
| Rebuild images s18 + s18-hardened (Coordinator recipe changes; kernel and most packages from sstate) | ~1.0 to 1.5 VM h, including the VM start and the copy back | cloud VM, **deallocated now**, about $0.19/h | **about $0.2 to $0.3** |
| Regression (81 + 39 bundles), hardened stories | ~2 to 3 h | Mac | $0 |
| Shortened soak (60 cycles + 1 h idle) | ~7 h wall clock | Mac | $0 (Stage B's soak also ran on the Mac) |
| Docs, ADR, REPORT-A1 | ~0.25 day | Mac | $0 |

I will announce the image build, name the estimate, and remind you to deallocate the VM afterwards.

## 9. Reuse register note (to add on approval)
`| 2026-10-31 | Ledger memory bound (P09 A1) | RFC 9162 compact range (frontier) for the Merkle root, already our hashing standard (ADR 0012); no new library; Trillian/Tessera/transparency-dev tiles were looked at only by name and NOT used (our log is one file of about 1 MB per 2,000 entries, not a service) | – | **modify** our `ledger.cpp`; **new** code ≈250 lines; no upstream clone touched |`
(I have not yet run `upstream-scout`; on approval I will do so first, per the reuse rule, and fix this line to what is actually found.)

## 10. Questions for Nurul
1. **Approve option (a)** (memory fix only, file format unchanged) as amendment A1 of P09, with the shortened-soak acceptance at the unchanged 5 % limit? Recommended. Alternative: (b) real rotation, ~5 times the work, needs a format change and a re-approval of ADR 0012; I recommend it only if flash space proves to be a problem.
2. **Soak length:** 60 cycles + 1 h idle (~7 h, recommended) or the full 120 cycles again (~22 h)? Both run on the Mac for $0.
3. **Peer daemon:** include its in-memory copy in A1 (adds about half a day and a peer-side soak that has not been run before), or leave it as a named later item (recommended; it was not part of the soak)?
4. **Cloud:** OK to wake the VM for about 1.5 h (about $0.3)? I will deallocate it right after.
5. **Naming:** the backlog line says "ledger rotation", but (a) does not rotate files. OK to keep that name, or rename it "P09-F1 ledger memory bound"?
