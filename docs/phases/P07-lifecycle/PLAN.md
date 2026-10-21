# P07 · Lifecycle (L1–L7) — PLAN

Status: DRAFT (waiting for Nurul's approval)   ·   Date: 2026-10-22

## 1. In plain words
Updating firmware is when things go wrong: a bad file, a bad moment (a leak), or a good file that behaves badly. This phase makes the emulated rack handle an accelerator firmware update safely: the file is checked and **staged** first, the **Coordinator may say "not now"** (leak, quarantine, hold), the new firmware is **re-checked by the trust plane** after it starts, and if it is not healthy within a **health window** the system **rolls back by itself**. The BMC also gets a small **self-healing** step for its own services and Sentinel config. At the end you can watch all of it live, and see measured numbers for how long the device is out of service in a staged update versus a one-step update.

## 2. Scope
In scope (inventory IDs):
- **L1** PLDM firmware update (Type 5): the BMC's own `pldmd` update agent talks to our emulated accelerator, which becomes a *firmware device* with **two banks** (A/B).
- **L2** staged two-pass update (pass 1 sends and verifies the image, pass 2 activates later), by carrying the in-flight upstream changes.
- **L3** safety gate: `PreUpdateTarget` unit asks the Coordinator before an update starts.
- **L4** health window + automatic rollback (new; nothing upstream).
- **L5** post-update attestation: `PostUpdateTarget` unit runs the trust plane on the new firmware.
- **L6** self-healing: Sentinel services and config on the BMC (restart with escalation, restore from golden copy).
- **L7** hitless experiments: **measure and prototype only** (dark-time baseline; systemd soft-reboot prototype). Documented finding: no kernel live-patching on the 32-bit AST2600.
- New fault block `fault/corrupt-image` (four forms).

Out of scope (and why):
- **BMC's own image A/B swap** (dual flash, watchdog alternate boot): QEMU's AST2600 does not emulate the swap (watchdog/flash registers keep only the enable bit; ast2600-evb has one flash chip) and our image has no bootloader environment. A harness-only swap would be a staged show, not a feature. Listed for P09 as "possible emulated rollback".
- Redfish `UpdateService` upload as the main route (works only partly at our pin; see §3). We start updates through the update agent's D-Bus API (and package-directory option); the Redfish route is a stretch task.
- Real hardware timings, real flash wear, real power loss: everything is emulated and labelled.
- Anything about the update-manager abort found in P06 (it concerns BMC-image uploads, which this phase does not use; it stays private under D-014).

## 3. What already exists (research summary)
Scout report 2026-10-22 (public sources only), plus my own reading of our pinned sources (pldm `71b1b2b675`).

| Need | Found | Decision | Reason |
|---|---|---|---|
| Update agent (BMC side) | `openbmc/pldm` `fw-update/` (UpdateManager, DeviceUpdater, inventory); in our pin | **reuse** | complete flow: RequestUpdate → PassComponentTable → UpdateComponent → RequestFirmwareData → Verify → Apply → Activate |
| Firmware device (device side) | `libpldm` `src/firmware_device/fd.c` (`pldm_fd_*`, merged 2025-01, v0.12.0, Apache-2.0 OR GPL-2.0+; ABI marked "testing"); Rust `mctp-rs/pldm-fw` as fallback reference | **integrate**: ctypes wrapper in our Python emulator; fallback: Python FD tested against libpldm as oracle | no new protocol code if the wrapper works; same library family as P02/P06 |
| Package builder | `pldm/tools/fw-update/pldm_fwup_pkg_creator.py` | **reuse** | makes valid DSP0267 packages |
| Staged update (two-pass) | list thread "Modifications in PLDM T5 flow to support SPI staged update" (NVIDIA proposal 2025-08-15; Intel 2025-08-28 offers to collaborate); **pldm 93800** "wait for manual activation" (Abhist Chauhan, Intel; open, updated 2026-10-14); **bmcweb 95483** "complete Staged tasks" (open); PDI 69991 (OnActivationRequest, merged 2026-03) | **integrate**: carry 93800 (+ 95483 only if the Redfish stretch is done) as patches (ADR 0011 pattern); never fork | work is in flight: do not duplicate; report test results to the authors (after the manager is asked, D-014) |
| Safety gate | pldm `condition_collector.hpp` + docs: `PreUpdateTarget` / `PostUpdateTarget` systemd units per component (merged 2026-08-18; doc 2026-09-28). Only job result "done" passes; a failed pre-unit aborts that component's update; **pldmd sets no timeout, so each unit must bound itself** | **reuse** | exactly the hook we need; our rule is a new unit that calls the Coordinator's `Decide` |
| Reboot guard | code-mgmt `reboot-guard-enable/disable.service` | **note only** | for BMC-image updates (out of scope) |
| Coordinator decisions | P05 rules already defer/deny `firmware.activate` on leak, hold and quarantine (E14 uses a decision only, no real update) | **modify** | new actions `firmware.stage`, `firmware.rollback`; E14's decision becomes a real update |
| Health window + rollback | **nothing upstream** (no hits in code-mgmt, pldm, docs, Gerrit) | **new** | small state machine in the Coordinator (ADR); rollback = ordinary re-update with the retained previous package |
| Post-update attestation | trust plane (P04: SPDM measurements, signed reference values, quarantine); upstream spdm 95925/95249 and bmcweb 88828/95995 are open and unrelated to updates | **integrate** | new reference values for the new version; trust check runs as the post-update unit |
| BMC self-healing | merged pieces: systemd `Restart=`, state-manager Quiesced + auto-reboot, `obmc-init` rwfs reset, docs `bmc-service-failure-debug-and-recovery.md`, `bmc-health-monitor.md`; no "repair from golden image" flow | **reuse** pieces + **new** golden-copy restore for Sentinel's own config | NIST SP 800-193 (protect / detect / recover) as public framing |
| Dual image on BMC | code-mgmt `bmc-static-dual-image` (merged 2022); QEMU has no swap | **not used** (out of scope) | see §2 |
| Hitless / low dark time | systemd soft-reboot (v254+; oe-core has 261.2); `arch/arm` does not select livepatch; kexec option exists on arm; no OpenBMC work found; "BMC Ready" defined in `bmc-boot-ready.md` | **new measurement**, prototype soft-reboot only | honest research slot |
| Update interlock for leak/thermal | nothing upstream | **new** (built on the gate) | already the E14 story |

Open upstream work to coordinate with (do not fork): Abhist Chauhan (Intel) — pldm 93800, bmcweb 95483; Tom Joseph (NVIDIA) and Jason Bills (Intel) on the list thread; Matt Johnston / Andrew Jeffery (Code Construct) — libpldm FD; Gary Beihl and others — spdm/ComponentIntegrity. Nothing is posted by us (D-014).

Facts changed since the brief: staged-update code now exists as open changes (brief said "no merged code" — still true, but open work exists); `PreUpdateTarget`/`PostUpdateTarget` are merged. I will update PROJECT_BRIEF "Lifecycle" after approval.

**Things I could not confirm yet (will be checked in task 1, before building on them):** whether `fw-update` is built and started in our image and what `fw-update-targets.json`/package-directory options it has; whether 93800 applies cleanly at our pin; whether `pldm_fd` builds on macOS with the testing ABI enabled.

## 4. Design
- **Where things live**
  - *Emulated accelerator* (`emulators/accelerator/`): new `fd.py` (ctypes around libpldm `pldm_fd`), `banks.py` (two banks, active pointer, digest check, state file), Type 5 announced in `GetPLDMTypes/Commands`.
  - *BMC image* (`meta-sentinel`): pldm fw-update configuration (targets JSON), patch 93800, units `sentinel-update-gate@.service` (pre), `sentinel-update-attest@.service` (post), `sentinel-heal.service`, Coordinator rules and update-session state.
  - *Bench/console*: blocks, package builder, bank/timeline panel.
- **Two banks.** Update writes the *inactive* bank; verify = digest check; activation flips the active pointer; the old bank stays. A device restart mid-transfer boots the old bank (power-loss story). Corrupting the *active* bank at rest makes the device boot the other bank and report it (device-side self-heal).
- **Rollback** uses no non-standard commands: the Coordinator re-sends the retained previous package (stored on the BMC) through the same update agent.
- **Data flow**
```mermaid
flowchart LR
  P[package builder] -->|pkg| UA[pldmd update agent]
  UA -->|pre unit| G[update-gate] -->|Decide firmware.stage / activate| C[Coordinator]
  UA <-->|PLDM Type 5 over the lane| FD[emulated accelerator FD: bank A / bank B]
  UA -->|post unit| T[update-attest] -->|SPDM measurements vs signed refvals| TR[trust plane]
  C -->|health window: alive? attested? no fatal CPER?| H{healthy?}
  H -->|yes| OK[confirm: ledger]
  H -->|no| RB[rollback: re-send previous package]
  C --> L[(ledger)]
```
- **Interfaces**: Coordinator D-Bus gains `Decide(firmware.stage|firmware.rollback)` actions and an update-session record (ledger types `update_staged`, `update_activated`, `update_confirmed`, `update_rolled_back`, `service_healed`); new rule ids in `rules.json`; block manifests below. No new Redfish routes (stretch: bmcweb 95483 for `StageUpdate`-style status).
- **New trace nodes** (docs/nodes.yaml): `fw-device`, `bank-a`, `bank-b`, `pldm-fwupdate`, `update-gate`, `update-attest`, `health-window`, `heal`.
- **Honest labels**: update agent and gate = built; staged flow = prototype (open upstream patch); rollback and health window = built (ours, emulated device); self-healing = prototype; hitless = research.

## 5. Blocks delivered
| Block id | Kind | Params | Requires → Provides | Status target |
|---|---|---|---|---|
| lifecycle/stage-update | stimulus | version (1.1.0), form (good/bad-firmware), pass (1 or 2) | bmc.running, device.accelerator → update.staged | prototype |
| lifecycle/activate | system | wait_s | update.staged → update.activated | prototype |
| lifecycle/post-update-attest | check | expect (accepted/quarantined) | update.activated → update.attested | built |
| lifecycle/rollback-check | check | window_s, expect (confirmed/rolled_back) | update.activated → update.settled | built |
| lifecycle/heal-check | stimulus+check | target (coordinator/mctpd/rules-file), expect | bmc.running → bmc.healed | prototype |
| lifecycle/dark-time | observe | method (device/bmc-reboot/soft-reboot) | bmc.running → timing | built (measurement) |
| fault/corrupt-image | fault | where (transfer/inactive-bank/active-bank/power-loss) | device.accelerator → image.corrupted | built |
| Changed: signal/accelerator | device | `firmware: {version, banks}`, `fd: true` | – | built |
| Changed: core/coordinator-decision | check | new actions | – | built |

## 6. Tasks in order
Each task: one commit, its own check. Mac first; the VM only for image builds.
1. **Facts pass (Mac, no VM).** Read the P06 rootfs export / pin for fw-update options; try `git apply --check` of Gerrit 93800 on pin `71b1b2b675`; build libpldm with testing ABI on macOS. Log results; if 93800 does not fit or `pldm_fd` does not build, stop and report options (timebox 3 attempts). — check: `make test` unchanged; LOG entry.
2. **Banks + FD in the emulator.** `banks.py`, `fd.py`, Type 5 advertised. — check: unit tests with libpldm UA-side encoders as oracle: full update, verify failure, power-loss, bank flip.
3. **Package builder.** wrapper over `pldm_fwup_pkg_creator.py`: good 1.1.0, corrupt-in-transfer, bad-firmware (valid package, firmware measures wrongly), signed reference values for 1.0.0/1.1.0. — check: `pldmtool`/libpldm parse accepts; tshark dissects Type 5.
4. **Image changes + VM build #1.** targets JSON, patch 93800, units (skeleton), Coordinator actions. — check: image boots; `busctl` shows update objects; `make smoke`.
5. **Update flow end to end (E20b one-pass first).** Blocks `stage-update` (pass 1+2 in one), `activate`. — check: story passes; wire cross-check agrees.
6. **Safety gate.** `sentinel-update-gate@.service` + rules; `TimeoutStartSec`. — check: leak/hold/quarantine ⇒ update does not start; ledger shows the decision.
7. **Staged flow (E20).** pass 1 → hold → pass 2. — check: device keeps serving on the old bank until pass 2.
8. **Post-update attestation (E22b).** unit + reference values + block. — check: tampered new firmware ⇒ quarantine.
9. **Health window + rollback.** Coordinator state machine; retained package; ledger entries. — check: unit tests (C++, sanitizers) + E23.
10. **`fault/corrupt-image`** four forms (E22). — check: each refused / healed as designed.
11. **Self-healing (E23b).** heal unit, golden copy, restart escalation. — check: kill daemon / corrupt rules file ⇒ restored, ledger entry; ledger itself is never "repaired" (evidence stays evidence).
12. **Dark time + hitless (E23c).** measure single-pass vs staged; BMC reboot vs soft-reboot prototype. — check: numbers in a run bundle; honest notes.
13. **Console panel** (banks, timeline, window countdown) + Playwright test.
14. **Regression + evidence + VERIFY + REPORT.** Regression on the new default image (the image changes), hardened variant smoke.

## 7. Verification and acceptance
Story numbers: PHASES.md says E19–E23, but E19 is taken (CVE watch, P06) and P08 owns E24–E26, so P07 uses **E20–E23c**.

| Check | Command / story | Pass criterion (measurable) | Evidence |
|---|---|---|---|
| One-pass update | `sentinel run stories/e20b-update-one-pass.yaml` | device ends on 1.1.0 in bank B, bank A kept; all Type 5 commands seen on the wire; decoders agree (tshark) 100 % | evidence/P07/ |
| Staged update | `e20-update-staged` | after pass 1 device still reports 1.0.0 and answers polls; after pass 2 reports 1.1.0; **dark time recorded for both forms** (e20 vs e20b) | evidence/P07/ |
| Safety gate | `e21-update-blocked-by-leak` (+ quarantined device, + open hold) | update does not start in all 3 cases; ledger has the decision; after release it succeeds | evidence/P07/ |
| Corrupt image | `e22-corrupt-image` (4 forms) | transfer-corrupt and inactive-bank-corrupt refused, active bank unchanged; power-loss boots old bank; active-bank-corrupt boots other bank | evidence/P07/ |
| Bad firmware | `e22b-update-bad-firmware` | post-update attestation ⇒ quarantine ⇒ automatic rollback to 1.0.0; ledger chain verifies | evidence/P07/ |
| Health rollback | `e23-health-window` | unhealthy new firmware (device stops answering) ⇒ rollback inside window + 10 s; healthy ⇒ `update_confirmed`; 3/3 runs each | evidence/P07/ |
| Self-heal | `e23b-heal` | killed Coordinator back in ≤ 10 s with ledger continuity; corrupted rules file restored from golden, hash recorded | evidence/P07/ |
| Dark time / hitless | `e23c-dark-time` | numbers for BMC reboot vs soft-reboot (3 runs each) recorded; livepatch finding written | evidence/P07/ |
| Upstream patch fit | `bench/check-*-patches.sh` | patch 93800 applies at the pin; list in `docs/upstream-status.md` | LOG |
| Tests | `make test` · C++ under ASan/UBSan · `make shield` | all pass (≥ 295 Python tests now) | VERIFY.md |
| Regression | all older stories on the new default image | ≥ 31/32 as before (three-lane-failover is the known I²C item, P08) | evidence/P07-regression/ |
| Wire | `make verify P=07` | tshark/decoder agree, no empty capture | evidence/P07/ |
| Docs | block READMEs, ADRs, reuse register | present | – |
| Cost | COST-LEDGER | within §11 | ledger |

## 8. Demo story for this phase
`stories/e20-update-staged.yaml` (+ flagship extension later in P09). The audience sees: the accelerator shows version 1.0.0 in bank A → a signed package is staged (pass 1: the image goes to bank B while the device keeps working) → a leak appears and the gate says **"not now"** → the leak clears, a person releases the hold → pass 2 activates → the device restarts into 1.1.0 → trust plane re-checks it → health window counts down → confirmed. Variant: the same with a bad new firmware ⇒ quarantine ⇒ automatic rollback.

## 9. Documentation outputs
Block READMEs (8), ADRs: 0028 device-side firmware and banks (FD via libpldm), 0029 staged flow = carry 93800, 0030 health window and rollback in the Coordinator, 0031 self-healing scope, 0032 dark-time definition and hitless findings. Glossary (bank, staging, activation, health window, rollback, dark time, golden copy), reuse-register rows, upstream-status rows, clean-room line, devlog, LOG, REPORT.

## 10. Risks and timeboxes
| Risk | Likelihood | Fallback | Timebox |
|---|---|---|---|
| `pldm_fd` ABI "testing" or macOS build problems | medium | Python FD (we already hand-write PLDM), libpldm as oracle; adds ~1 day | 3 attempts |
| Patch 93800 does not fit our pin / pldm behaviour differs | medium | adapt (small hunks) and record; worst case staged = prototype run with a hold in our Coordinator and say so | 1 day |
| Update over the serial lane too slow (many `RequestFirmwareData` rounds) | medium | small images (≤ 64 KiB); tune block size; measure and report | measure in task 5 |
| pldmd instability (P02 found crashes; I²C lane issue open) | medium | run updates on the serial lane only; I²C stays P08 | – |
| Health-window state in the Coordinator makes it too big | low-medium | split into `sentinel-updatewatch` daemon (ADR says so) | at task 9 |
| Self-healing scope grows (BMC image repair) | medium | fixed list in §6 task 11; image A/B stays out | review at task 11 |
| Scope (7 capabilities) too big | medium | cut list agreed with Nurul at task 9: L7 soft-reboot prototype, console panel, Redfish stretch | review at task 9 |
| Timing numbers misread as hardware | – | every number labelled "emulated, TCG on a Mac" | – |
| Similarity with open upstream work | low | carry patches, credit authors, nothing posted | – |

## 11. Effort and cloud cost estimate
Build ≈ 5–7 working days, mostly on the Mac. VM: 2–3 short sessions (image rebuilds of pldm + meta-sentinel; kernel unchanged). **Expected 1.5–3 VM hours ≈ $0.3–0.6; hard cap 6 h ≈ $1.2** (same as P06). I will announce each session, stop the machine after each, and log it.

## 12. Questions for Nurul
Proposed answers in bold; "accept all as written" is a valid reply.
1. **Device under update = the emulated accelerator; the BMC's own image A/B swap stays out (QEMU cannot do it).** Accept?
2. **Carry the in-flight staged-update patch (pldm 93800) instead of writing our own two-pass logic; if it does not fit, staged is shown as prototype with our Coordinator holding the activation.** Accept?
3. **Firmware-device side via libpldm through a Python wrapper; Python-only fallback if it will not build.** Accept?
4. **Health window default 30 s of emulated time (a story variable), rollback is automatic and then sets a hold that a named person must release before the next update.** Accept? (Alternative: recommend only, a person decides.)
5. **Rollback = re-send the previous package through the normal update path (no special commands).** Accept?
6. **L7: measure and prototype only; no live-patching claims (32-bit ARM has no kernel live-patch support).** Accept?
7. **Story numbers E20–E23c (E19 is taken; P08 keeps E24–E26); I update PHASES.md.** Accept?
8. **Redfish upload route is a stretch task only if time is left.** Accept?
9. **Cost cap 6 h / $1.2 as in P06.** Accept?

**Answers (Nurul, 2026-10-22):** accepted all nine proposals as written. Approval is Nurul's own step in his terminal.
