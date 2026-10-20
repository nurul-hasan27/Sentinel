# P03 · Error intelligence, Safety Coordinator, Evidence ledger (S6, S7, C2, C3) → M1 — PLAN

Status: DRAFT (waiting for Nurul's approval)   ·   Date: 2026-10-20

## 1. In plain words
P03 turns "a report arrived" into "here is what it means and what we did about it, and you can prove nothing was changed afterwards". The BMC decodes the AMD error report into named fields, shows it as a standard Redfish log entry (with the original bytes kept), a small decision-maker (the Safety Coordinator) reads it and gives a plain verdict ("memory error that cannot be repaired: recommend draining this server; hold firmware activation"), and every step is written into a tamper-evident log (the evidence ledger). Then we edit one line of that log and a separate checker names the exact record that was altered. At the end you can click from raw bytes to decoded fields to verdict to Redfish event to ledger entry. Everything is emulated.

## 2. Scope
In scope: S6 (decode incl. AMD), S7 (CPER → Redfish LogEntry/Event), C2 (Coordinator v1: rules file, holds, allow/defer/deny), C3 (Evidence ledger v1) and the three acceptance scenarios: **E04** AMD CPER decoded to Redfish (fields match the source, raw kept), **E05** fatal GPU error → one clear "drain" recommendation (event + hold + ledger entry), **E27** ledger tamper → verifier flags the exact record.
Backlog items picked up: live TUI run end to end; evidence runs from a clean git tree (script refuses a dirty tree); lane bring-up in the image (decision in §12 Q6); report-upstream items stay with Nurul.
Out of scope (and why): enforcing decisions on real actions (firmware activation arrives in P07, power/cooling in P05: P03 builds the decision engine, the hold list and the interface, and tests them with a stand-in requester; labelled "enforcement hooks planned"); hardware key storage (software key only, labelled).

## 3. What already exists (scout 2026-10-20; UNVERIFIED items are checked in the named task)
| Need | Found | Decision | Reason |
|---|---|---|---|
| CPER event-log framework in logging | In our image already: `Logging.CPER.*` D-Bus interfaces (PDI 4d2db8cc), phosphor-logging event extensions CPER Processed/Raw (ea99e22, merged 2026-10-06/07) | reuse | UNVERIFIED on the running image: task 7 |
| CPER Processor daemon | phosphor-logging 94825/94826/94827/94828/94911 (Patrick Williams): **in review, 5/5 with +2 from Matt Spinler, close to merge**; meson `cper-processor` | integrate: carry as patches until merged | do not write our own processor |
| libcper C++ binding it needs | libcper **94085** bindings-cxx (Patrick Williams): in review, no votes — hidden blocker; our libcper (3a81ccb) lacks it | integrate: carry as patch; may need rework | upstream HEAD wrap does not work in Yocto |
| pldmd → processor hand-off | pldm **94552** (Jayanth Othayoth, AMD): in review, 2× CR+1; not in our pldm 71b1b2b | integrate: carry as patch (on top of our local PDR fix) | |
| Redfish LogEntry with CPER | bmcweb **93952** (Sandeep Kumar, AMD): in review, **Ed Tanous CR-1, 24 comments, routes will change** (CPERRawLog → CPER, Systems only, no OEM passthrough) | integrate: carry as of a pinned patchset; accept route renames later | high risk, see §10 |
| AMD vendor-GUID plugin API | `<phosphor-logging/cper.hpp>` v1: C++ `.so` loaded from `/usr/lib/phosphor-logging/cper-decoders`, `Register{guid, handler}` → `Entry{key, json}` | new: AMD plugin `.so` built from the public `amd_cper.h` | no existing AMD CPER plugin found; AMD also merged `extensions/amd-event-log` (different feature: AFID messages) — coordinate before posting anything |
| Prior AMD CPER work | libcper 75550 abandoned 2025-02; docs 68440 "AMD BMC RAS" stale | reference only | |
| Tamper-evident log formats | RFC 9162 Merkle hashing; C2SP tlog-checkpoint + signed-note (Ed25519); Trillian/Rekor too heavy; journald FSS not enabled in image | align + new | hash-chained JSONL + signed checkpoints; RFC 9162 leaf/node hashing so Merkle proofs can be added without a format break |
| Crypto on the BMC | OpenSSL 4.0.2 in the image (Ed25519 via EVP); libsodium available in meta-oe but not installed | reuse OpenSSL | no new dependency on the BMC |
| Policy engine | OPA/Cedar too heavy for a 64 MiB flash; nothing in OpenBMC to reuse for this | new, small: JSON rules, first match wins | Cedar-shaped rules (principal/action/resource/when) so a later port stays possible |
| Acceptance test recipe | openbmc-test-automation 95198 (RPi/IPMI based, uses an abandoned D-Bus API) | modify the pattern: count entries before/after, fetch attachment, compare bytes | |
Corrections to PROJECT_BRIEF §4 (made in task 1): AMD now contributes to OpenBMC logging (`amd-event-log`, merged 2026-10-07/08); the CPER design doc merged 2026-08-27 (not 08-10).
Open upstream work we must coordinate with (people, changes): Patrick Williams, Matt Spinler, Jayanth Othayoth, Sandeep Kumar, Ed Tanous.

## 4. Design
- **BMC image (rebuild via meta-sentinel):** `cper-processor` enabled in phosphor-logging; carried patches (libcper 94085, logging 94825–94911, pldm 94552, bmcweb 93952) each checked against our pinned SRCREV on the Mac first; our AMD plugin `.so`; our `sentinel-coordinator` daemon (C++, nlohmann_json, OpenSSL, sdbusplus) with its rules file.
- **Flow:** accelerator → lane → pldmd → CPER processor (decodes standard sections, calls our AMD plugin for GUID 32AC0C78-…-81A2-…) → phosphor-logging EventLog entry (CPER.Processed + Raw) → bmcweb LogEntry (decoded fields, raw attachment) **and** → Coordinator (D-Bus signal) → verdict + hold → ledger. Every hop is also captured by the P01/P02 probes (journal, D-Bus, Redfish) so the console shows it.
```mermaid
flowchart LR
  A[accelerator emulator] --> P[pldmd] --> C[CPER processor + AMD plugin] --> L[phosphor-logging entry]
  L --> R[bmcweb Redfish LogEntry + raw attachment]
  L --> K[Safety Coordinator: rules.json] --> H[hold / verdict]
  K --> G[(Evidence ledger: hash chain + signed checkpoints)]
  C --> G
  G -. pulled to Mac .-> V[independent verifier (Python)]
```
- **Coordinator (C2) v1:** inputs = decoded CPER summary (severity, section type, fields), a count window, host state. Rules file (`/etc/sentinel/rules.json`): first match wins → verdict {allow, defer, deny} + plain-language text + recommended action + hold name. Interface on D-Bus `xyz.openbmc_project.Sentinel.Coordinator1`: `Decide(action, context)` → {verdict, reason, rule_id, ledger_index}, `Holds`, `Release(hold, who)`. Decisions are advisory in P03 (stand-in requester); real callers arrive in P05/P07.
- **Ledger (C3) v1:** append-only JSONL on the BMC (`/var/lib/sentinel/ledger.jsonl`): `{index, ts, type, body, prev_hash, hash}`, `hash = SHA-256(RFC 9162 leaf prefix 0x00 + canonical entry)`; every N entries and on demand a **signed checkpoint** in C2SP signed-note form (origin, size, Merkle root) using an Ed25519 key generated on first boot (software key: demo-grade, no TPM/HSM — labelled). Entry types: `cper_received`, `cper_decoded`, `verdict`, `hold_set`, `hold_released`, `checkpoint`.
- **Independent verifier (Python, runs on the Mac):** recomputes the chain and Merkle root, checks checkpoint signatures with the public key; names the **first bad index and why** (hash mismatch, broken link, bad signature, truncated vs a pinned checkpoint). A copy of the latest checkpoint is pinned on the Mac per run (external witness) so tail truncation/rollback is detectable; without a pinned checkpoint, truncation of the last entries after the last checkpoint is NOT detectable (stated limit).
- **New nodes** (docs/nodes.yaml): `cper-plugin`, `redfish-log`, `verifier`.

## 5. Blocks delivered
| Block id | Kind | Params | Requires → Provides | Status target |
|---|---|---|---|---|
| signal/cper-in-redfish | check | record, expect_fields | cper.sent → redfish.logentry | built |
| core/coordinator-decision | check | action, expect_verdict, expect_hold | cper.sent → coordinator.decided | built (decision engine); enforcement: planned |
| core/ledger-verify | check | pinned_checkpoint | coordinator.decided → ledger.verified | built |
| fault/ledger-tamper | fault | mode (edit_entry, delete_entry, truncate) | ledger.verified → ledger.tampered | built |
| (carry-over) TUI live end-to-end | demo system | – | – | built |

## 6. Tasks in order (one commit each; VM sessions are marked)
**Mac only (free)**
1. Brief corrections; fetch the five Gerrit chains at pinned patchsets; `git apply --check` / rebase each onto our pinned SRCREVs (libcper 3a81ccb, phosphor-logging ea99e22, pldm 71b1b2b + our fix, bmcweb bb6b9eb); record which apply. Check: report listing patch → applies yes/no → conflicts.
2. Coordinator core library (C++): rules parser and engine, holds, decisions; GoogleTest on the Mac (`brew install googletest`, size to be told first). Check: unit tests (first match wins, hold expiry, bad rules rejected with a message, windowed counts).
3. Ledger core (C++, OpenSSL): append, hash chain, Merkle root, signed checkpoint (Ed25519); and the Python verifier. Check: C++ writes → Python verifies; mutation tests (edit, delete, reorder, truncate, forged checkpoint) each flagged at the right index.
4. AMD CPER plugin decode function (C++), built against the v1 API header from the carried patch (header copy for Mac unit tests): decode the `amd_cper.h` GPU non-standard section into named fields. Check: byte-for-byte same fields as our Python decoder on the P02 sample records.
5. Rules for the demo (`rules.json`): fatal uncorrectable memory error → verdict "drain recommended", hold `firmware.activate` and `host.power_cycle` until acknowledged; corrected errors → log only, count window → escalate after N. Plain-language texts reviewed by the explainer agent. Check: rules validated by the core library.
6. Blocks, stories (`e04-amd-cper-redfish`, `e05-fatal-drain`, `e27-ledger-tamper`, flagship `hbm-error-to-verdict`), console Evidence-ledger screen (chain view, verify button, tamper highlight) and the TUI live run. Check: `sentinel validate`; Playwright on recorded fixtures.
**VM session A (billed; I announce it first)**
7. Recipes: enable `cper-processor`; carry the patches; plugin recipe; coordinator recipe (meson) installing rules and units. `build-image.sh parse` first (minutes). Then build. Check: new image boots; `busctl` shows the CPER interfaces, the processor and the coordinator.
8. Copy image to the Mac; deallocate.
**Mac**
9. E04: replay the AMD record, fetch the Redfish LogEntry and attachment; compare decoded fields and raw bytes with the source. Timebox: 3 attempts per blocker.
10. Coordinator live: E05 (verdict + hold + ledger entry).
11. Ledger live: pull ledger, verify, E27 tamper detection with the pinned checkpoint.
**VM session B (only if live testing finds glue bugs; short builds, ≈ 5–10 min each, max 4)**
12. Fix and rebuild.
**Mac**
13. Final evidence from a clean tree, `make verify P=03`, verifier agent review, REPORT, STATUS.

## 7. Verification and acceptance
| Check | Command / story | Pass criterion (measurable) | Evidence |
|---|---|---|---|
| E04 | `sentinel run stories/e04-amd-cper-redfish.yaml` | the Redfish LogEntry exposes every field our decoder shows for the source record (severity, section type, address, syndrome, firmware id…): 100 % equal; the raw attachment is byte-identical to the sent record (sha256) | evidence/P03/ |
| E05 | stories/e05-fatal-drain.yaml | fatal HBM error → exactly one verdict "drain recommended", hold set, 1 ledger entry per step (received, decoded, verdict, hold); corrected error → no hold | evidence/P03/ |
| E27 | stories/e27-ledger-tamper.yaml | for each tamper mode (edit, delete, truncate) the verifier reports the exact first bad index; an untouched ledger verifies clean | evidence/P03/ |
| Ledger cross-check | pytest | C++-written ledger verifies in Python; 5 mutation kinds each caught | evidence/P03/ |
| AMD decode parity | pytest | C++ plugin fields == Python decoder fields on all sample records | evidence/P03/ |
| Honesty | pytest + UI | labels: decision engine built / enforcement planned; software key; emulated; every event has a probe | tests |
| Cost | COST-LEDGER | VM hours and $ vs §11 | ledger |

## 8. Demo story
`stories/hbm-error-to-verdict.yaml`: raw CPER bytes (console highlights ranges) → decoded AMD fields → plain verdict ("memory error that cannot be repaired: drain this server; firmware activation on hold") → the Redfish log entry (opened in the console) → the ledger entry that recorded it (hash shown) → then "break it": edit one ledger line, run the verifier, see it name the exact record. Runnable with `--step`.

## 9. Documentation outputs
Block READMEs (4), ADR-0011 (carry unmerged upstream patches), ADR-0012 (rules engine and ledger format), ADR-0013 (key handling and limits), glossary (ledger, checkpoint, hold, verdict), reuse register, upstream-status rows, BACKLOG update, PROJECT_BRIEF corrections, manager log entry.

## 10. Risks and timeboxes
| Risk | Likelihood | Fallback | Timebox |
|---|---|---|---|
| Patches from 5 unmerged chains do not apply or build on our pinned SRCREVs | high | rebase carefully; drop to the closest compatible patchset; coordinate on Gerrit only after Nurul's go-ahead | 1 day; 3 attempts per patch |
| bmcweb 93952 changes under review (CR-1) | high | pin one patchset; accept route renames later; if unusable: show the decoded entry from D-Bus (`CPER.Processed`) in the console and label S7 **prototype** (not in Redfish yet) | half a day |
| libcper 94085 needs rework for Yocto | medium | carry a minimal Yocto-compatible version; label | 1 day |
| Cross-compiled coordinator glue (sdbusplus) has bugs that only show on the BMC | medium | short VM sessions (5–10 min builds), max 4; core logic is unit-tested on the Mac first | 4 sessions |
| AMD duplicate work (AMD engineers are active in this area) | medium | keep our plugin to the public GPU section; discuss with Jayanth/Sandeep before posting; no upstream post without Nurul's go-ahead | – |
| Image flash size (64 MiB) exceeded | low | drop pldmtool; check `do_image` size | 1 retry |
| Ed25519 via OpenSSL 4.0 API differences | low | EVP one-shot API; unit-tested on Mac OpenSSL first | – |

## 11. Effort and cloud cost estimate (before anything runs)
- **Build effort:** about 10–14 working days; most work on the Mac.
- **Cloud, session A (tasks 7–8):** carrying and building libcper, phosphor-logging, pldm, bmcweb (the heaviest, about 15–25 min) and two small new recipes on a warm cache: estimate **1.5–3 VM hours (≈ $0.3–0.6)**, including 2–3 quick QA-rule failures like in P02. Task 1's patch-fit check happens on the Mac first so we do not pay to discover conflicts.
- **Session B:** up to 4 short sessions, each ≈ 10–20 min VM time (≈ $0.03–0.07 each).
- **Total estimate: 2–4 VM hours ≈ $0.4–0.8. Hard cap: 6 VM hours ≈ $1.2 for the phase.** If session A passes 3 hours I stop and ask. I will ask before any session beyond B's four.
- **Mac:** `brew install googletest` (small; size shown first); Gerrit patch clones ≈ 0.5 GB in `bench/.cache/`; Python `cryptography` wheel (small). Mac free disk now 26 GB.
- All figures are estimates; actuals go to docs/COST-LEDGER.md.

## 12. Questions for Nurul
1. OK to **carry unmerged upstream patches** (Apache-2.0, labelled `Upstream-Status: Pending`) as the only way to get decoded CPER into Redfish today? (No fork of the chain; we follow it as it merges.)
2. **Gerrit / CLA:** do you have a Gerrit account and have you signed the CLA? Until you do, and until you have asked your manager, I will not comment on or post to any Gerrit change (including the AMD-related ones). Fine?
3. VM budget for P03: ≈ $0.4–0.8 expected, **hard cap $1.2** (6 VM hours). OK?
4. The ledger key is a **software key on the emulated BMC** (labelled demo-grade; a product would use a TPM/HSM). Acceptable for the manager demo?
5. A copy of the latest signed checkpoint is **pinned on your Mac** per run as the external witness (it is what makes tail truncation detectable). OK?
6. Lane bring-up: keep it driven by the bench over SSH (as now) or make the image bring lanes up by itself? I recommend keeping the bench (no value for P03 stories; revisit in P04).
7. `brew install googletest` for the C++ unit tests (small): OK?
