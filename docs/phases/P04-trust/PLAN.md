# P04 · Trust (T1–T7) + items carried out of P03 — PLAN

Status: AMENDED 2026-10-21 (amendments 1 and 2, waiting for re-approval)   ·   Date: 2026-10-20

> **Amendment 1 (2026-10-21, agreed by Nurul in chat):** (a) S7 is narrowed to the Redfish **LogEntry** (pull). Redfish **push events (SSE)** for new log entries move to P05, together with the leak events: the stock image has no rsyslog rule feeding bmcweb's event source (`/var/log/redfish`) — see LOG.md. (b) **E11 (post-quantum)** proves ML-DSA-65 **at emulator level** (DMTF requester ↔ responder, verified challenge signature, algorithm named) and is labelled `prototype`: spdmd-level PQC (change 95216) needs four more large unmerged changes (93245, 92689, 85916, …) and a libspdm 4.0 bump — see PATCH-FIT.md. (c) The responder runs natively on the Mac (spike succeeded), so the Linux-guest fallback and its +1–2 VM hours are no longer needed. Changed places are marked *[A1]*.
>
> **Amendment 2 (2026-10-21, found while building; needs Nurul's re-approval):** (a) the block `fault/skip-challenge` is **dropped**: "bug vs fix" is delivered by image variants (`fixed`, `unfixed` = the stack before CHALLENGE existed with no fixes, `nobindfix`), which is more honest than a switch that fakes the old behaviour; (b) **added** `trust/pqc-device-check` (the emulator-level E11 block) and stories `e10b` (silent device) and `e10u` (proof of the bind bug); (c) patches added to the plan's list: 0024 (compile against the pinned PDI/OpenSSL 4), 0025 (request RTT), 0026 (unanchored chain is a failure); (d) `trust/component-integrity-in-redfish` stays **prototype and empty**: bmcweb 88828 needs an `authenticating` association spdmd does not publish; the verdict is in the ledger and Coordinator instead; (e) the console "trust journey" is the existing Journey screen on trust-plane events; "Bug vs fix" is a new screen; (f) VM use was ≈1.7 h ≈ $0.32 (cap 8 h / $1.6).

## 1. In plain words
Until now the BMC trusted anything that said hello. In P04 a device that is attested must *prove who it is* (or be quarantined; devices never attested are not yet blocked, see VERIFY limits): it shows a certificate chain, answers a fresh "sign this" challenge, and reports measurements of its firmware that are compared with known-good values. A forged part (stolen certificate, tampered firmware, unknown maker) is refused at the exact step that open-source BMCs skip today, and the Safety Coordinator quarantines it. We also finish the four demo items we promised to finish here (terminal live run, console ledger test and button, missing trace hops, lane start-up inside the image). Everything stays emulated and labelled so.

## 2. Scope
In scope: T1 SPDM flows incl. CHALLENGE · T2 many endpoints · T3 provisioned trust anchors (no trust-on-first-use) · T4 reference-value store (CoRIM) · T5 appraisal / trust policy · T6 Redfish ComponentIntegrity · T7 post-quantum (ML-DSA) via libspdm 4.0 RC *[A1: emulator-level proof, prototype]* · "bug vs fix" console view.
Carried from P03 (mandatory, Nurul 2026-10-20): TUI live run · console ledger Verify button + Playwright tests · trace events for the processor → log-entry hop and Coordinator D-Bus calls *[A1: SSE push events moved to P05]* · serial-lane bring-up inside the image.
Out of scope (and why):
- Writing our own SPDM daemon, CHALLENGE, timeout, PQC or ComponentIntegrity code — each already exists as an open Gerrit change (see §3); duplicating would waste effort and annoy the authors. We carry them as patches and add only what is missing.
- Posting anything to Gerrit or the mailing list (no account/CLA yet). The `bind()` finding is written up privately; raising it on the existing change waits for Nurul's go.
- Hardware-backed (TPM) ledger key: not part of T1–T7. Proposed for P07 (where "post-update attestation" needs a device identity) — question 6.
- Firmware-activation enforcement (P07). Real hardware timings or certificates.

## 3. What already exists (scout 2026-10-20, read-only; UNVERIFIED items are checked in the named task)
| Need | Found | Decision | Reason |
|---|---|---|---|
| SPDM daemon | `openbmc/spdm` HEAD 25bb961 (2026-09-23, Apache-2.0): discovery + `Policy` D-Bus object merged; **no libspdm calls merged**. Recipe `spdm_git.bb`, distro feature `spdm` (91060). | integrate | Do not write a competing spdmd |
| VCA / GET_CERTIFICATE / MEASUREMENTS | NVIDIA chain, all open: Ratan Gupta 80264, 80272, 81123, 84019; Chinmay Hegde 80267, 80358, 83058; VCA 80311/80355/80359 (last update 2026-09-23) | integrate: carry as patches (T1) | Only implementation of the flows; CR+1 votes exist |
| CHALLENGE | two competing open changes: 94634 (Sayali Nikam, Qualcomm, stacked on 94632/94633) and 94663 (Vinothkumar S., AMI, CI −1, CR −1) | integrate 94634 | Further along; 94663 is a duplicate |
| Second endpoint fails | 80355 still does `bind(AF_MCTP, ANY, ANY, TYPE_SPDM, TAG_OWNER)` per client → `EADDRINUSE` (Renode findings, list 2026-April/038553; Matt Johnston: drop `bind()`, 038554). Nobody has posted the fix | modify: local patch dropping `bind()` (T2) | Our one possible upstream contribution; raise on the existing thread only with Nurul's go |
| Timeouts | 95257 / 95258 (Florian Sorin, ps3, CI +1) | integrate | Already in review |
| Trust anchors | Policy has no truststore. 92689 (Jino Abraham, CI −1) sets `LIBSPDM_DATA_PEER_PUBLIC_ROOT_CERT` but defaults to the sample CA dir. libspdm checks the anchor **only if a root cert is provisioned** → otherwise any self-consistent chain passes (= trust-on-first-use) | new (small): signed anchor store + provision root cert at start (T3), reusing 92689's loader idea | Needed to show "no TOFU"; a PDI change would be needed to upstream it |
| Reference values | IETF draft-ietf-rats-corim-11; `veraison/corim` (Go, Apache-2.0, v2.0.0-rc2), `corim-rs` (Rust), `cocli` v0.1.0 (2026-10-13). Nothing in OpenBMC. No standard SPDM→CoRIM profile found (UNVERIFIED) | reuse cocli on the host; new: thin mapping + signed compiled form for the BMC (T4) | Go/Rust verifiers are too big/unsuitable for a 64 MB flash BMC |
| Appraisal | `veraison/services` has a new `da-spdm` scheme (partial, immature). OpenBMC design `redfish-spdm-attestation.md` covers D-Bus/Redfish only | new: small appraiser inside the Coordinator, Veraison concepts for vocabulary (T5) | Keeps decisions in one place and in the ledger |
| ComponentIntegrity | bmcweb 88828 (Gary Beihl, ps15, 2026-10-19, CI +1, no code-review votes); GET works end to end only when spdmd publishes the "authenticating" association, which 25bb961 does not. Follow-ups 95995, 95259/95260 | integrate 88828 + small association shim if needed (T6) | Same author who found the April bugs |
| PQC | libspdm 4.0.0-rc3 (ML-DSA/SLH-DSA/ML-KEM, SPDM 1.4.1, OpenSSL only); spdm-emu main has `--pqc_asym ML_DSA_44/65/87`; spdmd 95216 (Jino Abraham, CI −1). meta-oe pins libspdm 3.8.2 (no PQC) | modify: bbappend libspdm → 4.0.0-rc3, carry 95216 (T7); label `prototype` | rc API churn; OpenSSL 4.0.2 compatibility UNVERIFIED |
| Responder | DMTF `spdm-emu` (BSD-3), `--trans MCTP_KERNEL --eid --net` over AF_MCTP (e9b30a0, 2026-07-19, not in meta-oe pin 5fca359); IBM puts spdm-emu in a rootfs (90504) | reuse | Genuine = sample chain; unknown = other CA; stolen = genuine chain + wrong key; tampered = patched measurement lib; pqc = `--pqc_asym` |
| Kernel | `CONFIG_MCTP`, serial, I²C, I3C, USB all `y` in meta-phosphor `mctp.cfg`; SPDM is user space on AF_MCTP type 5 | reuse | Nothing to change |
| Image size | `FLASH_SIZE=65536` KB; libspdm/spdmd size in image UNVERIFIED | measure in T11 | |
Open upstream work to coordinate with (public names only): Ratan Gupta, Chinmay Hegde (NVIDIA chain / spdm owners), Archana Kakani (IBM manager), Gary Beihl (88828, April findings), Sayali Nikam (94634), Jino Abraham (92689, 95216), Florian Sorin (timeouts), Manjeet Singh (Policy), Matt Johnston (AF_MCTP), Ed Tanous / Gunnar Mills (bmcweb), Sergei Trofimov (Veraison). **Nothing is posted or commented without Nurul's go.**
Fact changes for the brief (applied): April-2026 findings status, libspdm 4.0.0-rc3, 88828 patchset 15, CHALLENGE duplicates, AMD/Qualcomm/AMI/IBM chains.

## 4. Design
- **BMC:** `spdmd` from the carried chain (requester) with our patches (no `bind()`, anchors, association). Trust anchors and signed reference values live in `/etc/sentinel/trust/` (read-only data, signed with the provisioning key). The Coordinator gains an *attestation* event kind: `attestation_result {device, endpoint, steps_reached, failed_step, measurements_match, algorithm}` → rules → verdict (`trusted`, `rejected`, `quarantine`) and a hold `device-untrusted:<id>`. Everything is written to the ledger.
- **Host side (the "accelerator"):** an SPDM responder per identity. *[A1]* Native macOS build of `spdm-emu`/libspdm 4.0 (done, ADR 0015) and a bridge that carries MCTP type-5 messages between the serial lane and the responder's TCP socket. No Linux guest needed.
- **Console / host:** `sentinel corim` (wraps `cocli`) turns reference measurements into a CoRIM; a compile step produces the signed JSON the BMC reads. Console gets a *trust journey* (which SPDM step failed, in plain words) and the *bug vs fix* view.
- **Data flow:**
```mermaid
sequenceDiagram
  participant D as Emulated device (responder)
  participant L as MCTP lane
  participant S as spdmd (BMC)
  participant A as Appraiser (Coordinator)
  participant R as Redfish ComponentIntegrity
  S->>D: GET_VERSION / CAPABILITIES / NEGOTIATE (VCA)
  S->>D: GET_CERTIFICATE → chain checked against provisioned anchor (T3)
  S->>D: CHALLENGE (fresh nonce) → signature checked
  S->>D: GET_MEASUREMENTS (signed, nonce)
  S->>A: attestation_result (steps, measurements)
  A->>A: compare with signed reference values (T4/T5) → verdict + hold
  A-->>R: ComponentIntegrity state
```
- **Interfaces:** D-Bus `xyz.openbmc_project.Sentinel.Coordinator1.ReportAttestation(ss)` (new, root only); Redfish `/redfish/v1/ComponentIntegrity/*` (88828); new trace nodes `spdm-responder`, `spdmd`, `appraiser`, `trust-store`, `refvals`, `component-integrity` in `docs/nodes.yaml`.
- **Honesty labels:** SPDM chain = *carried, unmerged upstream*; appraiser + anchors = *built (prototype)*; PQC = *prototype (rc library)*; CoRIM parsed off-BMC; all certificates are test certificates from the libspdm sample generator; emulated, not real hardware.

## 5. Blocks delivered
| Block id | Kind | Params | Requires → Provides | Status target |
|---|---|---|---|---|
| `trust/attach-device` | device | identity genuine\|stolen-cert\|tampered-fw\|unknown\|pqc; lane; count (for T2) | bmc.running → device.attested-or-refused | built; `pqc` identity: prototype (emulator-level, not through spdmd) *[A1]* |
| `trust/provision-anchors` | system | anchor set (sample CA \| none) | bmc.running → trust.anchors | built |
| `trust/attestation-verdict` | check | expect verdict; expect failed_step | device.attached → verdict.read | built |
| `trust/quarantine-check` | check | device; action | verdict.read → quarantine.checked | built |
| `trust/component-integrity-in-redfish` | check | device | verdict.read → redfish.integrity | prototype (patch unmerged) |
| `fault/skip-challenge` | fault | — (reproduces the unfixed behaviour for "bug vs fix") | — | built |
Also finished here: `core/*` and `signal/*` P03 blocks get `tests/` folders (carried backlog item).

## 6. Tasks in order (each: one commit and its own check; VM sessions marked **VM**)
Part A — carried items (Mac only, no VM):
1. Rename the P03 follow-up stories `e06-…`/`e07-…` to `e05c-hold-blocks-reboot`/`e05d-hold-survives-restart` (E06–E11 are reserved for P04); fix docs and evidence paths. Check: `sentinel validate` all stories; grep finds no old names.
2. Trace hops: normalizer mappings for `phosphor-cper-processor` journal lines, logging `InterfacesAdded`, raw-file fetch and Coordinator D-Bus calls *[A1: SSE push events moved to P05 — S7 narrowed]*. [done] Check: mapping tests on the real P03 `journal.jsonl`/`dbus.jsonl`; `validate-run`; flagship trace shows the hops with probe names.
3. TUI live run: record a real terminal run of E05 and the flagship; headless Textual test that drives a live story with `--step`. Check: pytest + `terminal.cast` in evidence.
4. Console ledger: Verify button (new `POST /api/runs/{id}/ledger/verify`), tamper highlight, Playwright tests on fixtures copied from real P03 runs (E05 intact, E27 edit, E27c truncate). Check: `npx playwright test` passes.
5. Lane bring-up in the image: systemd unit that brings up the serial lane at boot (I²C/USB stay bench-driven; ADR says why). Check: bench `smoke` without SSH lane setup; story runs without `bench` setup step. (Image change goes into the single VM build in task 11.)
Part B — trust:
6. **Spike (half a day, 3 attempts):** responder platform — native macOS build of libspdm 4.0.0-rc3 + spdm-emu with PQC; if it fails, the qemu-aarch64 guest plan. ADR 0015. Check: `spdm_responder_emu` answers GET_VERSION from a requester on the Mac.
7. Patch-fit report `PATCH-FIT.md`: fetch the NVIDIA chain, 94634 (+94632/94633), 95257/95258, 88828, 95216 at pinned patchsets and test `git apply` against our SRCREVs (spdm 25bb961, bmcweb bb6b9eb, libspdm 3.8.2 → 4.0.0-rc3). Check: table patch → applies yes/no → conflicts.
8. Responder identities: script generating one directory per identity (genuine, unknown CA, stolen = wrong key, tampered = patched measurement lib, pqc ML-DSA-65). Check: requester on the Mac sees each identity behave as designed (cert chain OK/fail, CHALLENGE OK/fail, measurements differ).
9. Lane bridge: MCTP type-5 messages between the serial lane and the responder; capture in the pcap; `tshark` has an MCTP dissector (SPDM payload decoded by our decoder only; cross-check scope stated like P02). Check: SPDM handshake bytes cross the lane in a pcap.
10. Coordinator: `attestation_result` event kind, reference-value loader (signed JSON from `sentinel corim compile`), rules for `rejected`/`quarantine`/hold, `ReportAttestation`; Python cross-check of the compile step; unit tests (mismatch, unknown device, replayed nonce flag, bad signature on the bundle). Check: `make cpp-test`, pytest.
11. **VM session(s)** — image recipes: carry the chain + our patches (no `bind()`, anchors, association shim), libspdm 4.0.0-rc3 bbappend, 88828, 95216, lane unit; build **fixed** image and **unfixed** image (stock chain, no anchors, CHALLENGE absent) for "bug vs fix"; measure flash size; copy both to the Mac. Check: both boot; `busctl` shows spdmd and ComponentIntegrity; rootfs fits 64 MB; image sizes recorded.
12. Blocks, stories (E06–E11 + flagship `forged-part-refused`), console trust journey and bug-vs-fix view, block READMEs and `tests/`. Check: `sentinel validate`; Playwright on recorded fixtures.
13. Live runs E06–E11 on the Mac; fix glue bugs (≤4 VM rebuilds); evidence from a clean tree; P01–P03 regression stories on the new image; `make verify P=04`; verifier subagent; REPORT.md; STATUS.

## 7. Verification and acceptance
| Check | Command / story | Pass criterion (measurable) | Evidence |
|---|---|---|---|
| E06 genuine | `stories/e06-genuine-device.yaml` | all four SPDM steps (VCA, certificate, CHALLENGE, measurements) appear in the trace with probe sources; verdict `trusted`; measurements equal the CoRIM values; ComponentIntegrity shows the device verified | evidence/P04/ |
| E07 stolen certificate | `e07-stolen-cert.yaml` | chain verifies, **CHALLENGE signature fails**, verdict `rejected` with `failed_step=CHALLENGE`; on the *unfixed* image the same device is **accepted** | evidence/P04/ |
| E08 tampered firmware | `e08-tampered-fw.yaml` | all signatures verify, measurement ≠ reference → `rejected`/`quarantine`, hold `device-untrusted` set, `firmware.activate` for that device denied by the Coordinator | evidence/P04/ |
| E09 unknown maker | `e09-unknown-cert.yaml` | chain does not lead to a provisioned anchor → rejected at GET_CERTIFICATE; with no anchor provisioned (unfixed) the same device passes (shows the trust-on-first-use gap) | evidence/P04/ |
| E10 many endpoints | `e10-two-endpoints.yaml` | two devices attach, both attested, **no `EADDRINUSE`**; one silent device times out within the configured timeout without blocking the other; on the unfixed image the second endpoint fails with `EADDRINUSE` (journal line) | evidence/P04/ |
| E11 post-quantum *[A1]* | `e11-pqc-device.yaml` | ML-DSA-65 negotiated and the challenge signature verified between DMTF's requester and the pqc responder (SPDM 1.4); the verdict names the algorithm; labelled `prototype — emulator level, not through the BMC's spdmd` | evidence/P04/ |
| Bug vs fix | console view + `forged-part-refused.yaml` run on both images | same story, two outcomes side by side, each hop with its probe | evidence/P04/ |
| Coordinator | `make cpp-test` / `cpp-sanitize` | new tests pass; 30,000-input corruption test also covers the attestation parser | terminal |
| Carried 1 | headless TUI test + recorded run | pytest passes; `terminal.cast` of E05 | evidence/P04/ |
| Carried 2 | Playwright | ledger Verify button turns green on E05 fixture, red and names the entry on E27/E27c fixtures | evidence/P04/ |
| Carried 3 | trace of flagship | processor journal hop, log-entry hops and Coordinator D-Bus call present with probes; every live event has a probe *[A1: SSE push event not required]* | evidence/P04/ |
| Carried 4 | boot without SSH lane setup | serial lane up from boot in `smoke` | evidence/P04/ |
| Wire | `make verify P=04` | tshark agrees with our decoders on the MCTP headers of all captures; SPDM payload coverage stated honestly | evidence/P04/ |
| Regression | P01–P03 stories on the new image | all pass | evidence/P04-regression/ |
| Honesty | pytest `test_block_contract` + UI | labels `carried / built / prototype / planned`, "emulated", "test certificates" | tests |
| Image size | build log | rootfs fits 64 MB; sizes of libspdm, spdmd recorded | evidence/P04/ |
| Cost | COST-LEDGER | VM hours and $ within §11 | ledger |

## 8. Demo story for this phase
`stories/forged-part-refused.yaml` (runs with `--step`; runs on both images for "bug vs fix"):
1. A genuine device attaches: four SPDM steps lit up one by one, measurements match, verdict *trusted*, Redfish shows it verified.
2. Stolen certificate: the certificate is perfect, but the device cannot sign the fresh challenge — refused at CHALLENGE. On the unfixed build the same part is waved through.
3. Tampered firmware: signatures fine, the measurement differs from the signed reference — refused, device quarantined, firmware update for it blocked.
4. Unknown maker, then two devices at once, then a post-quantum device.
5. Break it: edit one ledger line; the checker names the entry.

## 9. Documentation outputs
Block READMEs (6) + `tests/`; ADR 0015 (responder platform), 0016 (SPDM chain carried as patches, what we add), 0017 (anchor store and signed reference values, CoRIM off-BMC), 0018 (lane bring-up in image); PATCH-FIT.md; glossary (SPDM, CHALLENGE, measurement, trust anchor, CoRIM, reference value, appraisal, quarantine); `docs/upstream-status.md` rows; reuse register; clean-room entries (SPDM/CoRIM specs, libspdm, spdm-emu); manager log entry; LOG/VERIFY/REPORT. Private note (gitignored) for the `bind()` finding — same rules as the pldmd finding.

## 10. Risks and timeboxes
| Risk | Likelihood | Fallback | Timebox |
|---|---|---|---|
| Chain patchsets do not apply/rebase onto our pins (they change weekly) | high | pin to the patchsets recorded in PATCH-FIT; refresh once; drop the least needed (95257, 95995) | 1 day |
| libspdm 4.0 PQC *[A1]* | – | emulator-level proof only (already working natively); spdmd-level PQC recorded in the backlog | – |
| Responder on macOS | – | **resolved**: builds natively (4 attempts, LOG) | – |
| 88828 needs an association spdmd does not publish | high | small shim; else block `prototype` with Redfish GET shown only | 1 day |
| Flash size exceeds 64 MB | low–medium | drop `spdm-utils`, trim sample certs; ADR | after first build |
| Scope too big for one phase | medium | order is A, then B tasks 6–11 for E06/E07/E09, then E08, E10, E11 last; anything cut goes to BACKLOG **by name, with Nurul's approval** | review at task 11 |
| Duplicate/competing upstream work | high | no upstream posting without Nurul; coordinate | – |

## 11. Effort and cloud cost estimate (announced before anything runs)
- Build hours: Part A ≈ 1 day, Part B ≈ 3–4 days of work, mostly on the Mac.
- VM: 2–3 image builds (fixed, unfixed, +1–2 fix rounds): **expected 3–5 VM hours ≈ $0.6–1.0; hard cap 8 h ≈ $1.6.** *[A1]* The responder fallback is not needed.
- Disk on the Mac: libspdm/spdm-emu build ≈ 1 GB, `cocli`/Go toolchain ≈ 0.3 GB, two more 64 MB images. VM disk unchanged.
- New installs (small): `go` (for `cocli`), maybe `cmake` extras. Will be told sizes before installing.

## 12. Questions for Nurul (all answered 2026-10-20/21: recommended answers accepted; amendment 1 accepted 2026-10-21)
1. P04 is large (T1–T7 + four carried items). I propose the order in §6 and will bring any cut to you by name — OK? Or split it into P04a (carried items + T1/T3) and P04b (T2/T4–T7)?
2. OK to carry the unmerged SPDM chain (NVIDIA, Qualcomm CHALLENGE, bmcweb 88828, PQC 95216) as patches, exactly like the CPER chain? No posting upstream.
3. OK to *write up* the `bind()`/EADDRINUSE finding privately (gitignored) and **not** post anywhere until you decide?
4. VM budget: expected $0.6–1.0, **hard cap $1.6** (8 h). OK?
5. OK to `brew install go` (≈250 MB) for Veraison's `cocli`?
6. TPM-sealed ledger key (hardware-backed): not part of T1–T7. I suggest P07 (post-update attestation). OK, or do you want it here as a stretch?
7. Responder plan: native macOS build first, small Linux guest as fallback. OK?
8. Story numbering: E06–E11 are reserved for P04 per PHASES.md, so I rename my two P03 follow-up stories (task 1). OK?
