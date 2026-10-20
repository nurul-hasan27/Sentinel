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

## 2026-10-20/21 · Part A finished (carried items)
Type: decision
- Trace hops (processor, log entry, raw file, Coordinator calls) mapped on real lines; headless TUI test drives a real live run of E05 with the `n` key; console Verify button with three Playwright tests on real P03 runs; **serial lanes now start by themselves at boot** (`sentinel-mctp-auto`) — proven in E06: the bench only watches, no SSH, no mctpd restart.
- Redfish SSE push events: not possible on the stock image (no `/var/log/redfish` rsyslog rule); moved to P05 (plan amendment 1).

## 2026-10-21 · The carried SPDM stack did not compile against our pinned image: five separate causes
Type: error (build attempts A–D, 4 × 1–3 min each on the VM)
1. spdmd returned 6 values for `SPDMGetSignedMeasurements`; the pinned phosphor-dbus-interfaces (4d2db8c) returns **7** (`OpaqueData`) and the certificate as `object_path`; `hex0x()` does not exist in the pinned phosphor-logging. Fix: our patch 0024 (compat).
2. `X509_NAME` is `const` in OpenSSL 4.0 (OE-core pin): `getNameOneline(const X509_NAME*)`. Same patch.
3. Our own Coordinator glue used `sdbusplus::message::object_path` (it is `sdbusplus::object_path`) and the wrong tuple.
Lesson: an unmerged upstream stack is written against the master of its day; the patch-fit check ("applies") says nothing about "builds". `bench/check-spdm-patches.sh` now checks the order for all variants before a VM hour is spent.

## 2026-10-21 · First live SPDM attestation: five bugs found by running it, one by one
Type: error / discovery (builds E–J, ≈3 min each)
1. **Receive deadlines of microseconds.** With request RTT 0 (95257 applied, 95258 not) libspdm's deadline for the first messages is a few µs: a device answering in 3 ms is "timed out" (VERSION passed, CAPABILITIES failed, differently each run). Fix: patch 0025 sets the RTT to 1 s (same idea as 95258).
2. **`SPDMGetSignedMeasurements` types.** The method takes `size` = `u` on 32-bit ARM; our call used `t`. Then a typed reply read gave a bare `EINVAL`; reading the reply raw (error name, signature) found nothing wrong — the earlier failure was the call type. Lesson: log why, not just that.
3. **An unknown maker was TRUSTED (E09).** libspdm reports a chain that is internally consistent but does not lead to a provisioned root as the *warning* `LIBSPDM_STATUS_VERIF_NO_AUTHORITY` and still returns the chain; the carried spdmd only checks `LIBSPDM_STATUS_IS_ERROR`. So provisioning the anchor alone did nothing: trust on first use survived. DMTF's own requester prints "matches no provisioned root, continuing". Fix: patch 0026 treats it as a failure when anchors are provisioned.
4. **Anchors worked only sometimes (E10).** libspdm stores the *pointer* to the root certificate it is given; our loader freed the bytes. With one device the freed memory happened to survive; with two it did not (genuine device "not anchored"). Fix: keep the bytes for the life of the transport (patch 0022 amended).
5. **bind() fix proven.** Without our patch 0021 the second endpoint fails with "Failed to bind MCTP socket / Failed to create MCTP socket for EID 10 / SPDM transport initialization failed" while the first is verified (story E10u on the `nobindfix` build); with it both devices are verified (E10).
Also found and kept private: `SPDMGetSignedMeasurements` calls libspdm with request attribute 0, i.e. **without** asking the device to sign the measurements, so the returned "signed measurements" are not signed (the CHALLENGE is the only freshness proof). Upstream follow-ups 95272 and 95995 touch this. Same handling as the `bind()` finding: private note, no posting.

## 2026-10-21 · Timing: why two failover stories needed a second attempt
Type: discovery
Report-to-report time on the P04 image: median 0.147 s (P03 image 0.235 s) but 2 % of reports take over the emulator's 1 s acknowledgement timeout (P03 image: 0.8 %), so the device resends and a failover story sometimes switches lane one report early (`hbm-error-cable-cut` once, `three-lane-failover` twice out of 3 runs). Cause is probe/host jitter in the emulation, made slightly worse by `sentinel-mctp-auto` asking mctpd about a lane with no device every 5 s (now backing off to 30 s). The first failing attempts are kept in `evidence/P04-regression/flaky-first-attempts/`. The Coordinator decision block now accepts resent reports (every copy gets one verdict).
Worth showing in "What it took"? yes

## 2026-10-21 · Responder platform and image size
- spdmd 2.4 MB (libspdm linked in), Coordinator 0.46 MB; image still 64 MiB flash, rootfs fits (build succeeds); `evidence/P04/image-p04-*.manifest`.
- Variants: `fixed` (default), `unfixed` (stock chain before CHALLENGE, no fixes), `nobindfix`. All three apply in order (`bench/check-spdm-patches.sh`).
- On the **unfixed** build the BMC never asks the device a single identity question (no VCA flow in the stack at that point): a forged part is simply accepted (`device.use` ALLOW) — that is the "bug" in the bug-vs-fix view.
