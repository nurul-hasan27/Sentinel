# P04 · LOG (errors, decisions, dead ends — written as they happen)

## 2026-10-20 · A1 stories renamed; a race in my own P03 block found by the re-record
Type: error
Symptom: re-recording `e05c-hold-blocks-reboot` failed once with `hold set: got None, wanted 'drain-recommended'`.
Cause: `core/coordinator-decision` stopped polling as soon as the *verdict* entry existed; the Coordinator writes the *hold* entry a few milliseconds later.
Fix: after the verdict appears, wait 0.7 s and re-read the ledger once. Time lost ≈ 10 min. Lesson: a check that reads "the latest state" must wait for the whole write sequence, not its first entry.
Worth showing in "What it took"? no

## 2026-10-20 · A2 trace hops: arrival order vs. real order
Type: decision
- New mappings (`orchestrator/mappings/cper.yaml`) show: CPER processor received the report (journal), log entry created / exists / raw bytes fetched (D-Bus), Coordinator Decide/Release (D-Bus). Tested on real lines from the P03 E05 run.
- Finding: the journal probe delivers lines in batches (~0.3 s after the event), the D-Bus monitor almost immediately, so in `trace.jsonl` "log entry created" can appear *before* "processor received". Both probes carry the BMC's own clock (`__REALTIME_TIMESTAMP`, `timestamp-realtime`), so the true order is recoverable; we keep arrival order (a reorder buffer would delay live events and mis-order them against orchestrator events) and **say so** here. Backlog: show BMC time in the evidence view.
- Finding: **no Redfish SSE event is delivered for a new CPER log entry.** The stock image has no rsyslog rule writing `/var/log/redfish` (bmcweb's source of EventService events), so only the LogEntry (pull) exists, not the Event (push). This needs the rsyslog rule plus an event source (journal messages with `REDFISH_MESSAGE_ID`); it belongs with the leak events of P05. **Plan amendment proposed (S7 narrowed to LogEntry in P04; push events in P05) — waiting for Nurul.**
Worth showing in "What it took"? yes

## 2026-10-20 · A3/A4 done
- TUI: headless Textual test drives a real live run of E05 with the `n` key (3 min); screenshot kept in `evidence/P04/tui/`.
- Console: `POST /api/runs/{id}/ledger/verify`, Verify button, red tamper row, 3 Playwright tests on real P03 runs copied as fixtures (E05 intact, E27 edit, E27c truncate).
- A5: serial-lane start-up unit + script written in meta-sentinel; **cannot be tested until the image is built** (task 11). The bench's `bring_up_lanes` restarts mctpd, which would undo the unit's work; to be adapted and tested with the image.

## 2026-10-20 · B6 responder spike: native macOS build needed 4 attempts (timebox was 3)
Type: error
1. `cmake`: `Darwin is not supportted` — spdm-emu's top-level CMake only knows Linux/Windows. Patched Darwin in (3 places).
2. `add_subdirectory ... SPDM-Responder-Validator ... not an existing directory` — validator submodule not fetched; set `-DBUILD_VALIDATOR_SAMPLES=OFF`.
3. Build died with `Error running link command: no such file or directory` — the CLANG toolchain block wants `llvm-ar`/`lld`, not present on macOS.
4. `-DTOOLCHAIN=NONE` + removing the GNU-ld-only `-static -Wl,--start-group` flags from the link line: **both `spdm_responder_emu` and `spdm_requester_emu` build and complete a full handshake incl. CHALLENGE; ML-DSA-65 challenge signature verifies.**
Went one attempt over the timebox because the failure had become tooling-only (no design risk); reported here. Fallback (Linux guest, +1–2 VM h) is **not needed**. Reproducible: `bench/build-spdm-emu.sh` (pins spdm-emu f7fa183, libspdm 6cb52f2, OpenSSL 3.5.9 = 45e844f; patches in `patches/spdm-emu/`).
Worth showing in "What it took"? yes

## 2026-10-20 · B7 patch fit: sequential `git apply` is the wrong test; rebase is the right one
Type: error → decision
First try (apply 20 changes one after another) "failed" for 14 of them. Cause: the stack was written against an older master (72e3ea9) and `git apply` has no context for the two master commits since (32e9f8b, 25bb961). Fetching the tip's `refs/changes/..` and `git rebase --onto 25bb961 72e3ea9` rebased all 19 commits **without a conflict**. Result and the PQC finding are in PATCH-FIT.md.
- 95216 (PQC in spdmd) depends on 93245, 92689 (secure session) and 85916 (TCP transport); it does not apply on the core stack. **Plan amendment proposed: E11 proves ML-DSA at emulator level, labelled `prototype` — waiting for Nurul.**
- Sandbox lesson: Gerrit REST works read-only with plain `curl`/`urllib` (`)]}'` prefix to strip); nothing posted.
Worth showing in "What it took"? yes

## 2026-10-20 · B8 identities
- All five pretend devices behave as designed (tests in `test_spdm_identities.py`): genuine passes everything; **stolen-cert: certificate chain verifies, CHALLENGE signature FAILS**; unknown: chain does not lead to the trusted root (fails at GET_CERTIFICATE); tampered-fw: all crypto passes but the first measurement hash differs (`8d531d77…` vs `e253a294…`); pqc: ML-DSA-65 negotiated and challenge verified.
- Gotchas: the requester insists on reading an RSA-3072 requester certificate even when not doing mutual auth (copy the `rsa3072/` folder); a readiness probe that connects and disconnects uses up the responder's single connection (wait instead); `os.killpg` on an exited process group raises `PermissionError` on macOS.
Worth showing in "What it took"? no
