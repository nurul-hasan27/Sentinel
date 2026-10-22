# P07a · Lifecycle closure and BMC self-update (H1 + H2 hardened) — PLAN

Status: DRAFT (waiting for Nurul's approval)   ·   Date: 2026-10-22
Builds on: P07 (docs/phases/P07-lifecycle, unchanged, prototype baseline for H2). Decision record: ADR 0033. Research behind this plan: RESEARCH-NOTES.md in this folder.

## 1. In plain words
P07 showed a safe firmware update in the emulator, and the review showed where it is weak: a package can be installed before anyone checks who made it, the device can be switched by a reset the gate never sees, anyone with root can release a safety hold under any name, a compromised BMC can erase the evidence, and nothing recovers the BMC's own firmware. **Part S** closes each of these as far as an emulator honestly can, and writes down exactly what only hardware can settle. **Part H1** then builds the BMC updating itself while the server keeps running, including the blind window when nobody watches fans and leaks. At the end you can watch each refusal and each recovery live, and read a table that says "closed in the emulator", "closed only with hardware", or "open", per item.

## 2. Scope
In scope: S1 signed release list; S2 reset-path audit and device-side activation policy; S3 authenticated, independently approved hold release; S4 off-box ledger checkpoints and key protection; S5 BMC firmware recovery (bench-emulated) ; S6 lifecycle stories on the hardened image; S7 like-for-like timing with a throttled link; H1 BMC self-update with the blind window; threat model document.
Out of scope (and why):
- Real hardware validation (exit criterion 6): needs hardware; this plan only prepares the test plan.
- BMC **image upload through the update manager**: blocked until D-014 is resolved (private abort finding; Gerrit 95704 and 95755 are open, overlapping and not applied). H1 swaps images at the bench level instead and says so.
- Hitless / zero-dark-time claims: that is the research track P07h. P07a measures dark time but claims no hitless result.
- Redfish upload route, per-device SPDM re-negotiation, production key ceremony.
Exit criteria status after this plan (from EXIT-CRITERIA.md): 1 closed in the emulator (hardware remainder: key custody); 2 closed as a design demo (hardware remainder: board reset ownership, device vendor policy); 3 closed in the emulator (remainder: off-box approver custody, BMC root-of-trust); 4 closed in the emulator with a TPM stretch; 5 **not closed** (bench-emulated fallback only); 6 not started.

## 3. What already exists (research summary; details RESEARCH-NOTES.md)
| Need | Found | Decision | Reason |
|---|---|---|---|
| Package authenticity | DSP0267 leaves signing out of scope; v1.3 has an unsigned optional manifest field; pldm and libpldm check only a CRC32; code-mgmt has an OpenSSL signature scheme (not Ed25519-friendly); TUF / SUIT / OCP SVN as models | **new** small detached Ed25519 release manifest, **modify** pldm to hand the package to the check before RequestUpdate | no standard to reuse; our Coordinator already verifies Ed25519 |
| Reset ownership | no public standard; SPDM mutual-auth session is the closest primitive | **new** device-side activation token (design demo); SPDM mutual-auth as a stretch lead | label honestly as a design demo |
| Hold release | bmcweb keeps the username inside; identity/audit APIs in review (93412, 88948, 76959); TUF threshold signatures | **new** off-box signed approvals (2 of n); **integrate** later with the upstream identity work | do not build a parallel identity path in bmcweb |
| Ledger protection | C2SP signed-note/checkpoint/witness formats; swtpm + tpm-tis-i2c boots ast2600-evb in QEMU's own tests | **integrate** C2SP formats; TPM key as stretch | small, Ed25519, offline-verifiable |
| BMC recovery | static dual-image, ABR hooks, U-Boot bootcount; QEMU has no boot-source switch | **reuse** the design, **new** bench-level A/B fallback (emulated), hardware part open | QEMU cannot do it |
| Blind window | pid-control failsafe off by default; board-specific fixes only; docs silent on cooling | **new** thermal-plant simulator + Coordinator preparation + host watchdog + catch-up | no public design |
Open upstream work to coordinate with (do not fork): code-mgmt 95704/95755 (image verify), 93412/88948/76959 (identity and audit), openbmc/spdm session work. Nothing is posted by us (D-014).

## 4. Design
- **S1 release manifest.** `sentinel.release/v1` JSON: device class, releases [{version, sha256, rollback_of?}], minimum version, revoked hashes, issued, expires, key id, Ed25519 signature (provisioning-style key, separate release role). `sentinel release sign/verify` tool on the host. Coordinator method `VerifyRelease(sha256, version?)`. pldm patch `0004`: before RequestUpdate, pldmd writes the received package to a file and passes its SHA-256 to the pre-update unit (small change; fallback: the unit hashes the file). The gate refuses unless the hash is in a valid, unexpired, unrevoked manifest at or above the minimum version, or is a listed rollback package of the running version. Every path through pldmd (direct StartUpdate included) passes the pre-unit, so no caller can skip it. Failure = nothing sent, `update_failed` stage "release" in the ledger.
- **S2 reset paths.** `docs/security/reset-paths.md`: inventory of every way to reset, power-cycle or activate the emulated device and who can do it. Device-side policy in the emulator: a pending image switches only when it carries an **activation token** (Ed25519, Coordinator key, bound to image hash + device + nonce + expiry) delivered in a vendor message; a reset without token boots the old bank and keeps the image pending. The Coordinator issues tokens only after `allow`. One story per path.
- **S3 hold release.** Roster of approvers (id, role, public key) signed by the provisioning key. `Release(hold, approvals[])` needs two valid approvals from distinct approvers in required roles, bound to hold name, the ledger index where the hold was set, nonce and expiry; replay refused. The recorded identity is the approver key id, never typed text. Host tool `sentinel approve sign` (off-BMC). Legacy free-text release removed. Honest limit: root on the BMC can still stop the Coordinator; S4 alarm and (hardware) measured boot are the answer.
- **S4 ledger.** C2SP-format signed checkpoints (index, head hash, time) leave the BMC every N seconds/entries to a host-side witness emulator that cosigns and keeps its own append-only copy; alarms: heartbeat missing, index goes backwards, chain mismatch, ledger file absent/reset. Key interface `KeyStore` with a file backend and an emulated-TPM backend (stretch: swtpm + tpm-tis-i2c on the bench; needs a kernel/device-tree change and a VM kernel build).
- **S5 BMC recovery (emulated).** Bench holds image A and B; a bench-side watchdog relaunches QEMU with the other image when Redfish does not come up within T; BMC image signature enforcement stays as in the hardened variant. Labelled "bench-emulated, not hardware"; real WDT/ABR, secure boot and external-programmer recovery stay in the hardware plan.
- **S6** first-login step in lifecycle stories; E20b/E22b/E23b on the hardened image. **S7** lane throttle (bytes/s) in the emulator; staged vs one-step at three image sizes and two link rates; a linear model extrapolates to realistic sizes, labelled "model".
- **H1.** `emulators/thermal`: fan and pump plant (temperature rises when cooling stops) and a "host" emulator (workload heartbeat that must keep running). Coordinator **blind-window preparation** before a BMC restart: record a fixed safe fan/pump state, arm a host-side watchdog that raises an alarm and holds the safe state if the BMC is silent longer than a limit, and checkpoint event cursors; **catch-up** after restart: re-read leak lines, pump/valve state and the CDU simulator event log since the cursor, then respond as if live. Block `lifecycle/bmc-self-update` swaps the image at the bench level (no upload) and measures the blind window from probes. Optional (stretch): a peer Coordinator (simulated A2) covers the window.
- New nodes: `release-manifest`, `witness`, `approver`, `activation-token`, `thermal-plant`, `host-emu`, `peer-coord`.
- Data flow (S1+S2): package → pldmd (hash) → gate → Coordinator `VerifyRelease` → allow → device → pending image → activation request → Coordinator issues token → device switches.

## 5. Blocks delivered
| Block id | Kind | Params | Requires → Provides | Status target |
|---|---|---|---|---|
| lifecycle/release-check | check | form (unsigned, wrong-key, expired, revoked, modified, downgrade, direct-call) | device.attached → release.checked | built |
| lifecycle/reset-path | fault+check | path (host-power-cycle, physical, direct-pldm, gpio-forced, activate-command, token-replay) | update.staged → reset.checked | prototype (device policy is a design demo) |
| core/approve-release | stimulus | hold, approvers, form (typed-name, wrong-role, same-person, replay, expired) | coordinator.decided → hold.released | built |
| core/witness-check | check | form (delete-ledger, truncate, rewind, stop-heartbeat) | coordinator.decided → witness.checked | built |
| lifecycle/bmc-recover | fault+check | form (corrupt-image-A, hang-boot) | bmc.running → bmc.recovered | prototype (bench-emulated) |
| lifecycle/bmc-self-update | system | prepare (true/false), image | bmc.running → bmc.updated | prototype |
| observe/dark-time | observe | target (component/control/monitoring), poll_ms | bmc.running → timing.measured | built |
| Changed | lifecycle/stage-update, lifecycle/activate, fault/corrupt-image, trust/attach-device, core/coordinator-decision, system/bmc-boot | | | |

## 6. Tasks in order (each: one commit, its own check)
Part S first, then the S review stop, then H1.
1. Threat model + reset-path inventory docs (`docs/security/`). — check: reviewed by `verifier` subagent for gaps.
2. Release manifest format, tool, Coordinator `VerifyRelease`, unit tests, manifest parser fuzz run (libFuzzer on the Mac). — check: `make test`, fuzz 10 min without crash.
3. pldm patch 0004 + gate integration + image build 1. — check: `bench/check-pldm-patches.sh`; story E30 (7 refusals, nothing sent, ledger record).
4. Device activation token + `lifecycle/reset-path` + stories E31 per path. — check: no path switches without token.
5. Approver roster, `Release(approvals)`, host signing tool, `core/approve-release`; migrate older stories to the new release call. — check: E32 (forged name, wrong role, same person twice, replay, expiry all refused); older stories pass.
6. Witness emulator, checkpoints, alarms, `core/witness-check`, key interface; E27 family extended. — check: E33 (attacker deletes ledger and key: alarm within the heartbeat limit, witness copy verifies the old chain).
7. TPM stretch (timebox half a day, 3 attempts): swtpm + tpm-tis-i2c, key sealed in TPM. — check: ledger signs with the TPM key; else documented "not achieved".
8. Bench A/B BMC recovery + `lifecycle/bmc-recover`. — check: E34 (corrupt A: B boots, recovery time measured).
9. Lifecycle stories on the hardened image (first-login step). — check: E35.
10. Lane throttle + timing runs + model. — check: E36 table in a run bundle (raw numbers).
**STOP: S review** (report, evidence, verifier review; exit-criteria table updated; your acceptance of S).
11. `emulators/thermal` + host emulator + unit tests.
12. Coordinator blind-window preparation and catch-up; unit tests (ASan/UBSan).
13. `lifecycle/bmc-self-update` + `observe/dark-time`; stories E37 (classic restart: measure), E38 (with preparation: leak during the window is caught up, detection delay measured), E39 (corrupt BMC image: recovery). Peer BMC story E3a as stretch.
14. Regression of all older stories on the new images, hardened smoke, wire cross-check, console panel update, docs, VERIFY, REPORT, verifier review.

## 7. Verification and acceptance
| Check | Command / story | Pass criterion (measurable) | Evidence |
|---|---|---|---|
| Release list | E30 | each of 7 bad forms (unsigned, wrong key, expired, revoked, modified package, below minimum, direct StartUpdate) refused with **0 bytes sent** (device events empty) and a ledger record; a good package passes; rollback package listed passes | evidence/P07a/ |
| Manifest parser | fuzz | 10 min libFuzzer, 0 crashes; unit tests incl. truncated/oversized/duplicate keys | evidence/P07a/fuzz |
| Reset paths | E31 | for each of 6 paths: bank does not switch without a valid token (version unchanged, image stays pending); with a valid token it does; replayed/expired/wrong-image token refused | evidence/P07a/ |
| Hold release | E32 | 5 forms refused; valid 2-of-n approval releases; ledger records the approver key ids; free-text release removed (negative test) | evidence/P07a/ |
| Ledger | E33 + E27 family | deletion, truncation, rewind, key deletion all raise a witness alarm within 2 heartbeat intervals; witness copy verifies the prefix; honest restart does not alarm | evidence/P07a/ |
| TPM stretch | E33t | key sealed in swtpm used for signing, or documented as not achieved | LOG |
| BMC recovery (emulated) | E34 | corrupt image A: BMC reachable on B within the stated limit, 3/3 runs; a good A is not abandoned | evidence/P07a/ |
| Hardened | E35 | E20b, E22b, E23b pass on the hardened image | evidence/P07a/ |
| Timing | E36 | 3 sizes x 2 rates, raw numbers; model fit error stated; table of device-unavailable vs total duration for staged and one-step | evidence/P07a/ |
| Blind window | E37, E38 | classic: missed leak detected only after restart (measured delay); prepared: safe state held for the whole window, leak caught up within X s of resume (X fixed in R0 of H1 after E37), 3/3 runs; zero events lost that exist in a persistent source | evidence/P07a/ |
| BMC image recovery | E39 | corrupted new BMC image: bench fallback boots the old image, blind window measured | evidence/P07a/ |
| Tests | `make test`, `make cpp-sanitize`, `make shield`, console | all pass | VERIFY.md |
| Regression | older stories on the new default image | all pass (known flaky three-lane-failover reported as such) | evidence/P07a-regression |
| Wire | `make verify P=07a` | tshark and our decoder agree, no empty capture | evidence/P07a/ |
| Docs | READMEs, ADRs, glossary, threat model, reset-path inventory, exit-criteria table updated | present | – |
| Cost | COST-LEDGER | within section 11 | ledger |

## 8. Demo story
`stories/e30-release-refused.yaml` first: the audience sees seven bad packages refused before a byte moves, then the good one; then E32 (a typed-in name is refused, two signatures release the hold); then E37/E38 side by side: the blind window with and without preparation, with the thermal plant temperature drawn from the real trace.

## 9. Documentation outputs
Block READMEs (7 new), ADRs 0034 release manifest, 0035 activation policy, 0036 approvals, 0037 ledger checkpoints and key store, 0038 bench A/B recovery, 0039 blind-window preparation; docs/security/{threat-model,reset-paths}.md; EXIT-CRITERIA.md table updates; glossary; reuse and upstream registers (95704/95755 tracked, not carried); LOG; REPORT with plain-English summary first; devlog.

## 10. Risks and timeboxes
| Risk | Likelihood | Fallback | Timebox |
|---|---|---|---|
| pldm patch 0004 is bigger than expected | medium | unit hashes the staged file; document | 1 day |
| Device-side token is only a demo (vendor-specific in reality) | certain | label "design demo"; hardware plan lists the real requirement | – |
| TPM path needs a kernel rebuild and may not work on the Mac | medium-high | key interface with software backend, labelled | 3 attempts / half a day |
| QEMU cannot model BMC dual boot | certain | bench-level A/B, labelled | – |
| Existing stories break when free-text release is removed | medium | one migration helper in the bench; run regression early | task 5 |
| Thermal plant is only a model | certain | state its equations and that it is not hardware | – |
| Scope (13-17 days) | medium | S review stop; H1 only after; peer BMC and TPM are stretch | review at S stop |
| BMC image path tempts a test of the update manager | low | blocked until D-014; no uploads | – |

## 11. Effort and cloud cost estimate
Effort 13-17 working days (S about 8-10, H1 about 5-7), mostly on the Mac. Cloud: image builds are 2-4 minutes each (sstate warm); the TPM stretch adds one kernel build (about 30-40 minutes). **Expected 2-4 VM hours, about $0.4-0.8; hard cap 6 h / $1.2.** Announce each session, deallocate after each.

## 12. Questions for Nurul
Proposed answers in bold.
1. **Part S before H1, with a review stop between.** Accept?
2. **S1 verification placed in the pre-update unit plus a small pldm patch (0004), not in a new daemon.** Accept?
3. **Hold release: 2-of-n off-box approvals; the legacy typed-name release is removed.** Accept (older stories are migrated)?
4. **Activation-token device policy is a labelled design demo.** Accept?
5. **BMC recovery in P07a is bench-emulated only; exit criterion 5 stays open for hardware.** Accept?
6. **TPM key protection is a time-boxed stretch, not a promise.** Accept?
7. **H1 swaps BMC images at the bench level; no uploads until D-014 is resolved; 95704/95755 are tracked, not applied.** Accept?
8. **Story numbers E30-E39 for P07a (E24-E26 stay with P08).** Accept?
9. **Cost cap 6 h / $1.2.** Accept?
