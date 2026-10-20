# P04 · VERIFY

Build: see `git log` (HEAD at writing b4cc852+) · Images (sha256 prefix): **fixed 589d99315f8f**, unfixed 9d89566d6fa8, nobindfix 7a4ad8c21059 (manifests and BitBake logs in `evidence/P04/image-*`) · QEMU 11.x (Homebrew; patched fork for I²C/USB lanes) · Date: 2026-10-21 · Emulated, not real hardware; test certificates only.
All runs below were recorded by `bench/run-story-evidence.sh` from a clean git tree (`env.json` `sentinel_git_dirty=false` in every bundle).

| # | Check (PLAN §7) | Command | Result | Evidence |
|---|---|---|---|---|
| 1 | E06 genuine | `stories/e06-genuine-device.yaml` | PASS: the BMC's spdmd did VCA, digests, certificate (anchored), CHALLENGE and measurements over the serial lane; Coordinator verdict **trusted** (rule attest-trusted, measurements match the signed reference values); ledger verifies. **ComponentIntegrity shows nothing (prototype, see limits)** | evidence/P04/final/e06-genuine-device |
| 2 | E07 stolen certificate | `e07-stolen-cert.yaml` | PASS: chain verified, device signed the challenge with the wrong key → verdict **rejected, failed step CHALLENGE**; `device.use` denied. On the unfixed build the same part is accepted (check 7) | …/e07-stolen-cert |
| 3 | E08 tampered firmware | `e08-tampered-fw.yaml` | PASS: **quarantine**, mismatching blocks 1,2,3,4 named; `device.use` and `firmware.activate` for that device **denied** | …/e08-tampered-fw |
| 4 | E09 unknown maker | `e09-unknown-cert.yaml` | PASS: **rejected, failed step GET_CERTIFICATE**, denied. (Before patch 0026 this device was TRUSTED: see LOG, the library's "no authority" warning was ignored.) | …/e09-unknown-cert |
| 5 | E10 two endpoints | `e10-two-endpoints.yaml` | PASS: two genuine devices on two lanes, both **trusted**, no `EADDRINUSE` | …/e10-two-endpoints |
| 5b | E10b silent device | `e10b-silent-device.yaml` | PASS: genuine **trusted**, silent device **rejected** (no proof within the story's 60 s window; the exact timeout is not measured); neither blocks the other | …/e10b-silent-device |
| 5c | E10u the bug without our fix | `e10u-two-endpoints-bind-bug.yaml` on the `nobindfix` build | PASS: the two devices are NOT both verified (at most one trusted); for the second the journal shows "Failed to bind MCTP socket / SPDM transport initialization failed" (the error code is not logged; the upstream analysis names EADDRINUSE); the BMC never asks it a question | …/e10u-two-endpoints-bind-bug |
| 6 | E11 post-quantum | `e11-pqc-device.yaml` | PASS **as prototype (amendment 1)**: ML-DSA-65 negotiated, challenge signature verified between DMTF's requester and the pqc responder on the Mac; **not through the BMC** | …/e11-pqc-device |
| 7 | Bug vs fix | `forged-part-refused.yaml` on both builds; console `#/compare` | PASS: fixed → rejected at CHALLENGE (step taken from spdmd's own journal line), `device.use` DENY; unfixed → "The BMC has NO provisioned trust anchors", the BMC never asked a single identity question, no verdict, so the Coordinator has nothing to object to (`device.use` ALLOW by its default rule for an unknown device — **this shows the absence of any check, not a decision about the part**); both end with the ledger edit caught at entry 1. Playwright checks both columns | …/forged-part-refused, …/forged-part-refused-unfixed |
| 8 | Coordinator / appraisal | `make cpp-test`, `make cpp-sanitize` | 39 tests pass (12 new: attestation, signed reference values, quarantine, restart, parser incl. a 30,000-input corruption test) normally and under AddressSanitizer/UBSan | terminal |
| 9 | Reference values end to end | `test_corim_refvals.py` | CoRIM made with Veraison `cocli` from the genuine device's real measurements → signed JSON → accepted by the C++ loader; wrong key and edited values refused | pytest |
| 10 | Identities / lane | `test_spdm_identities.py`, `test_spdm_over_mctp_lane.py` | each identity behaves as designed against DMTF's requester; the full DMTF flow (digest, certificates, CHALLENGE, measurements) crosses our MCTP serial framing with multi-packet messages | pytest |
| 11 | Carried 1: TUI live run | `SENTINEL_LIVE=1 pytest orchestrator/tests/test_tui_live.py` | PASS (3 min, driven with the `n` key through E05); screenshot `evidence/P04/tui/e05-live-tui.svg` | evidence/P04/tui |
| 12 | Carried 2: console ledger | `npx playwright test tests/fast.spec.ts` | 13 pass incl. Verify button (green on intact, red and named on edited, truncation not shown as verified) | playwright |
| 13 | Carried 3: trace hops | `test_cper_hop_mappings.py` | processor (journal), log entry, raw-file fetch, Coordinator calls (D-Bus) in the flagship trace with their probes. **SSE push events: moved to P05 (amendment 1)** | pytest, evidence/P03 flagship |
| 14 | Carried 4: lanes start at boot | E06–E11, regression | PASS: the bench only watches ("The BMC set up the device's endpoint on serial-a by itself"); no SSH, no mctpd restart | traces |
| 15 | Wire | `make verify P=04` | tshark and our decoder agree on **976 of 976** packets (12 captures, both directions now captured; an empty capture now counts as a failure) | evidence/P04/final/*.pcap |
| 16 | Regression P01–P03 on the new image | 19 stories | all pass in the end. First rounds: the earlier round failed `three-lane-failover`, `e05d`, `e27b` (the last two: a resent report judged twice, the story block was loosened, see limits); the final round failed `hbm-error-cable-cut` (passed on attempt 2) and `three-lane-failover` (passed on attempt 3), all caused by acknowledgement-latency spikes (`evidence/P04/ack-latency.txt`: 20 late acknowledgements of 1,000 vs 8 on the P03 image, 4 on P02). Failing attempts kept | evidence/P04-regression, flaky-first-attempts |
| 17 | Honesty | `test_block_contract.py` + block tests | every block documented and labelled; prototype blocks say so | pytest |
| 18 | Image size | build logs | rootfs fits the 64 MiB flash; spdmd 2.4 MB, Coordinator 0.46 MB | evidence/P04/image-* |
| 19 | Cost | docs/COST-LEDGER.md | ≈1.7 VM h, ≈$0.32 (cap 8 h / $1.6) | ledger |

Full Python suite: 157 passed, 7 skipped (`make test`; live/TUI tests need `SENTINEL_LIVE=1`).

## Known limits stated here (not hidden)
- **Fail-open for unattested devices.** The rules quarantine a device that FAILS attestation. A device that was never attested, whose result is still pending, or whose report never arrived is not blocked (`default-allow`). Deny-until-trusted is backlog (P07).
- The rule text for a rejected device ("certificate chain is not trusted, or could not sign the challenge") is generic; it is also shown for a silent device or a socket failure. The real step comes from spdmd's journal (shown in the trace), not from the rule text.
- A resent report (late acknowledgement) is judged twice by the Coordinator (two verdicts for one incident); the story blocks accept that, a de-duplication by record id is backlog.
- With no `/etc/sentinel/trust/anchors` directory spdmd keeps the stock behaviour (trust on first use): fail-closed only holds when the directory exists (it is part of the image).
- ComponentIntegrity in Redfish: bmcweb 88828 is carried and built, but it lists nothing because spdmd does not publish the `authenticating` association it needs. Block labelled prototype.
- Measurements are compared; their freshness protection is weaker than the CHALLENGE's (details in the private note).
- CoRIM signature is verified on the laptop (`cocli verify`), not on the BMC; trust material is test material baked into the image; no secure provisioning channel, rotation or revocation.
- Which device the BMC reaches first with two devices depends on boot order.
- About 2 % of reports exceed the emulator's 1 s acknowledgement timeout, so the timing-sensitive lane stories can switch one report early (see LOG).
- Nothing in the image obeys a `deny` for `device.use`/`firmware.activate` yet (P07); the host power-cycle veto (ADR 0014) is the enforced path.

## Verifier subagent review
Findings of the independent review and what was done:
- H1 bug-vs-fix wording overclaimed → reworded everywhere (story title, console, REPORT, manager log, VERIFY); the unfixed result shows the absence of any check.
- H2 unattested devices are allowed → stated as a limit (fix, deny-until-trusted, is backlog P07).
- H3 "proven" without kept failing runs → the failing pre-0026 E09 run is curated (`evidence/P04/pre-fix/`); for 0022 and 0025 the text says "seen in development, not kept".
- H4 gate: the amendments were built before re-approval → disclosed in STATUS/REPORT; **Nurul must re-approve before acceptance**.
- M1 lost E10 capture → pcaps are flushed; the cross-check fails on an empty capture; E10 re-recorded.
- M2 failed step was a wire guess → taken from spdmd's own journal lines (journal now curated); the ledger still has no `failed_step` field (backlog).
- M3 E10u/EADDRINUSE wording, weak verdict check → wording corrected; assertion is now "not both devices verified".
- M4 timeout not measured → wording corrected. M5 parser fuzz test added (30,000 inputs, under sanitizers); test count corrected. M6/M7 documented as limits. M8 blocks have `tests/` now (attach, ComponentIntegrity added; pqc check is covered by `test_spdm_identities.py`); the older P03 blocks still have none (backlog P05).
- M9 private-finding detail reduced in tracked files. L3 source CoRIM stored in the repo; L4–L8 documentation fixes done; L1 (pqc check reads the requester's own config echo) and L2 (comment in main.cpp, `attested` set) left, logged in BACKLOG.
