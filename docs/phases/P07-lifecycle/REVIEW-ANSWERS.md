# P07 · Answers to the owner's review questions, remaining risks, follow-up (2026-10-22)

Status of this document: written answers only. Nothing here changes the code or the approved plan; items marked DECISION need Nurul. P07 is **not production ready and does not claim to be**: it is an emulated demonstration with test keys.

## 1. Why are firmware packages not signed and verified before installation? What does the check afterwards give?
- **Why not:** at our pin the BMC's update agent reads packages with libpldm's legacy decoder, which accepts only package header format revision 1 (DSP0267 1.0.0). That format has no signature field, and neither pldmd nor the device we emulate verifies one. A signature check before installation is therefore not something we could switch on; it would have to be added (a signed release list checked by the gate, or a patch to the agent).
- **What the check afterwards gives:** after the restart the device is re-authenticated (SPDM) and its measurements must equal the signed known-good set *for the version we meant to install*. It catches: wrong or modified firmware that measures differently (E22b), a device that still runs the old firmware, mixed fingerprints. It does **not** give: prevention (the bad image is already running during the check and the 30 s window), protection against firmware that reports correct measurements while misbehaving, or authenticity of the package itself.
- **Risk:** a malicious package is installed first and detected later. **Follow-up (DECISION):** signed release list (package hash + version, signed with the provisioning key) checked before the first byte, in the gate and in the update agent; BACKLOG item exists.

## 2. Like-for-like downtime with realistic sizes and links
- **Not available yet and I will not invent it.** The numbers in the report are emulated: a 16 KiB test image over a local socket, with the transfer size deliberately reduced (64 bytes per request) in two stories. "Window 3 s against 9-42 s" is a definition (committed to the update from the first byte, against only the reset); the device keeps answering during a transfer in both forms, and its silent time is the same 3 s.
- **What I can state, as arithmetic and not as a measurement:** one-step window = transfer + verify/apply + restart + re-attestation + health window; staged window = restart + re-attestation (+ health window). For an N-byte image on a link of B bytes/s the saving is about N/B. Example (assumption, not measured): 64 MiB over a 100 kbit/s management link is about 90 minutes of transfer that staging moves out of the maintenance window; over 1 Mbit/s about 9 minutes.
- **Follow-up:** a measured comparison needs either a throttled lane in the emulator (bytes/s limit on the serial socket) with a realistic image size, or hardware. The throttled-lane version is cheap and I propose it as the first follow-up (DECISION).

## 3. Preventing activation through reset paths that bypass the gate
- **What is enforced today:** every update that goes through the update agent (any caller of StartUpdate) passes the pre-update gate; staged activation by the BMC goes through `sentinel-device-reset`, which asks the Coordinator.
- **What is not prevented:** a reset of the device by any other means (power cycle by the host, a physical reset, a PLDM or vendor command from elsewhere, anything with root on the BMC) switches the bank. We only *detect* it afterwards (firmware drift record, post-update check).
- **What real prevention needs (design, not built):** the BMC must own the device's reset and power path (board design: reset line and power sequencing only controllable by the BMC), or the device must refuse to activate a pending image without a token from the BMC (device-side policy, vendor-specific), or the host reset path must be gated by the same Coordinator rule (the host power-cycle gate exists from P03 for the BMC's own power manager, not for the accelerator's own reset). **DECISION:** which of these the target platform can do.
- **Also stated in ADR 0029:** the gate sees only the requested apply time; a self-activating package under a staging request is detected, not prevented.

## 4. Recovery if the BMC's own firmware or flash image is corrupted
- **Not covered by P07 and not demonstrated anywhere in this project.** The emulator has one flash chip and no alternate-boot swap; our self-healing repairs Sentinel's own services and files, not the image.
- **Known mechanisms (public, OpenBMC):** dual-image options in phosphor-bmc-code-mgmt (static dual image with alternate boot through the watchdog), a golden image, u-boot environment fallback, and out-of-band reflash with an external programmer; NIST SP 800-193 describes protect / detect / recover. None of these were exercised here.
- **Follow-up (DECISION):** test on hardware that has two flash banks (below), and decide whether Sentinel should gate and verify BMC image updates the way it does accelerator updates (item in BACKLOG).

## 5. Planned tests on physical hardware before production
Nothing has been run on hardware. Proposed list, not committed anywhere:
1. Update flow on a real accelerator or board with a real PLDM firmware device: packages, transfer rates, verify/apply times, activation behavior, real recovery mode.
2. Power-loss and brown-out injection during transfer, verify and apply; bank integrity afterwards.
3. Reset-path audit: every way to reset or power-cycle the device, and which of them the BMC can gate.
4. Real SPDM device: measurement stability across versions, session loss after restart, certificate chain with real keys; key provisioning and rotation.
5. Timing: link bandwidth, error rates, retries, the 30 s health-window default against real boot times.
6. BMC image: dual-bank swap, watchdog fallback, corrupted-image boot, reflash procedure, secure boot chain if present.
7. Thermal/leak interlock on a real cooling loop with a safety review of what an update may do during a leak.
8. Security review and a fuzz/negative-test pass of the update agent and the gate on the real build; vendor and security-team sign-off; soak of repeated update/rollback cycles.

## 6. How are hold releases authenticated, and how is the ledger protected?
- **Hold release:** only root on the BMC can call the Coordinator (D-Bus policy). The "named person" is a free-text string; there is **no per-person authentication** and no second factor. Anyone with root can release a hold and name anyone. **DECISION / follow-up:** tie releases to the BMC's authenticated Redfish accounts and roles (the account that made the request is recorded by the service, not typed), and require a different role than the one that triggered the hold.
- **Ledger:** entries are hash-chained and each entry is signed with an Ed25519 key kept on the BMC (`/var/lib/sentinel/ledger.key`); a witness file and an independent verifier on another machine check the chain (stories E27, E27b, E27c show edit, delete and truncate being detected, not prevented). A root attacker can delete the whole ledger and key and start a new one, or rewrite it and re-sign it if the key is theirs to use; detection then depends on a copy outside the BMC (the witness/checkpoint). **Follow-up (DECISION):** export checkpoints off the BMC regularly (a fleet service), protect the key in hardware (TPM or the BMC's secure element), and treat a missing or reset ledger as an alarm.
- The healer never repairs the ledger (ADR 0031); any Record from a root process is accepted for the fixed types and the caller is not recorded.

## 7. Explicit review of acceptance criteria and deviations (for your decision)
| # | Item | Plan said | What happened | Proposed |
|---|---|---|---|---|
| a | E23 timing | rollback inside window + 10 s | decision 16-19 s after the hang; restoration verified 60-63 s after (emulated) | accept restated wording, or amend PLAN and re-approve |
| b | E23b timing | back in <= 10 s | 8.7 s final run, 11.4 s earlier run | accept as "met in the final run, not guaranteed" |
| c | Health window placement | in the Coordinator | shell program under systemd, Coordinator holds the facts (ADR 0030; the risk table allowed a split) | accept, or ask for a C++ version |
| d | Added scope | - | BMC-driven device reset (GPIO), recovery mode, task watcher + CancelUpdate, explicit rollback rule, single-use rollback announcement | accept |
| e | Redfish upload route | stretch | not done | defer |
| f | Hardened image | smoke | only the P06 hardened stories were run on it; lifecycle stories use SSH and were not | accept or add a first-login step |
| g | Regression | >= 31/32 | 40/40 after one test-step fix (E05c) and one latency rerun (flagship); both failing bundles kept | accept |
| h | "Realistic" downtime | measured | emulated only (see 2) | follow-up |
Plan wording was left as approved (PLAN.md is untouched and still matches its recorded hash); if you want these recorded as an amendment, say so and I will amend and ask for re-approval.

## Remaining risks (summary)
Unsigned packages (1); activation by other reset paths (3); BMC image recovery untested (4); no hardware validation (5); unauthenticated hold releases and an attackable ledger on a compromised BMC (6); emulated timings (2); the update-manager abort and the pldm failure-path notes are private and unreported (D-014).

## Suggested follow-up order
1. Signed release list in the gate and the agent (1). 2. Throttled-lane measurement with a realistic size (2). 3. Release authentication through Redfish accounts and off-box ledger checkpoints (6). 4. Reset-path audit and design with the target board (3). 5. BMC image dual-bank test (4). 6. Hardware validation plan (5). Items 1-3 fit before P09; 4-6 need hardware or a platform decision.
