# Decisions log (plain language, newest at the bottom)

Purpose: one place to explain *what we chose, why, what else we considered, what it cost*.
Format per entry: date · decision · why · alternatives · cost/impact · evidence/ADR.

## 2026-10-19 · D-001 · Where work runs
- **Decision:** Claude Code, editing, docs, git, Python and web-console work run on Nurul's Mac. Only heavy jobs (OpenBMC build, QEMU bench, SPDM/PLDM tests, long soaks) run on an Azure Linux VM that is switched on only while needed.
- **Why:** The Mac (M1, ~40 GB free) cannot run Yocto builds; the Azure credit ($100) is finite, so the VM must not idle.
- **Alternatives:** Claude Code inside the VM over SSH (simpler, but the VM bills while we merely think).
- **Cost:** Saves most compute hours. See COST-LEDGER.

## 2026-10-19 · D-002 · Cloud offer
- **Decision:** Azure for Students ($100, no card, hard spending cap).
- **Why:** Free credit already available; hard cap means no surprise bill.
- **Risk:** Student subscriptions limit regions and vCPU quota; the VM size is chosen only after checking quota with `az vm list-usage` (no spend before that).

## 2026-10-19 · D-003 · Repository
- **Decision:** Private GitHub repo now, public later.
- **Why:** The clean-room check (nothing from the internship/employer) is still open; going public before it is reviewed is the riskier order.

## 2026-10-19 · D-004 · Starter kit adopted with one fix
- **Decision:** Unpacked the Sentinel Claude kit (rules, phase gate, agents, templates). Replaced GNU-only `sha256sum` with `shasum -a 256` in the phase-approval script so approvals work on macOS. Kept the original README intro and moved the kit README to `docs/KIT-README.md`.
- **Why:** The kit assumed a Linux host; approvals happen on the Mac.

## 2026-10-19 · D-005 · VM size forced by quota
- **Finding (real `az vm list-usage`, centralindia):** total regional limit 6 vCPUs; v5-family VMs have quota 0; v3/v4 families allow 4 vCPUs each. Only regions centralindia, uaenorth, eastasia, indiasouthcentral, malaysiawest are permitted.
- **Decision:** use a 4-vCPU / 16 GB VM from the DSv4 family (`Standard_D4s_v4`, ≈ $0.19/h, estimate) instead of the planned 8-vCPU machine. `D4s_v3` is not offered in centralindia; fallback is `D4ds_v4`. Dry-run validation (`az vm create --validate`) passed for D4s_v4 on 2026-10-19; nothing created.
- **Impact:** first OpenBMC build roughly 2× slower (≈ 5–8 h, ≈ $1–1.5); same total cost per build, just longer wall-clock. Add swap and cap BitBake threads to avoid running out of memory.
- **Alternative rejected:** asking Microsoft for a quota increase — Students subscriptions are rarely granted it, and it would block the start.

## 2026-10-19 · D-006 · Budget currency and repo
- **Finding:** The Azure portal budget is in INR (a first draft of 60 INR ≈ $0.70 was a mistake). Credit shows "9,599" (≈ $100 at current rates; the portal's currency label is not reliable).
- **Decision:** Monthly budget alert set to **5,000 INR** (alerts at 50/80/100%); treat the credit as ≈ $100 until the portal says otherwise.
- **Repo:** Private GitHub repo `nurul-hasan27/Sentinel`, created by Nurul; remote `origin` over SSH.

## 2026-10-20 · D-007 · P00 closed with two scoped-down items
- **Decision (Nurul):** the automated CVE scan moves from P00 to P06 (H7); meta-sentinel stays unwired until P02.
- **Why:** the scan needs a large vulnerability-database download (Mac disk / extra VM hours) and there was nothing yet for meta-sentinel to hold.
- **Result:** P00 delivered a built, booting evb-ast2600 image, SBOM (690 packages) and an upstream check for CVE-2026-16141 (no fix yet). Cost ≈ $1.9 (estimate).
- **Lesson for the manager:** the first build took 9 h on a 4-vCPU student-quota VM; later builds reuse the cache.

## 2026-10-20 · D-008 · The demo runs on the laptop, and shows only real data
- **Decision:** the whole demo system (bench, probes, runner, terminal and web console) runs on the Mac using the image built in the cloud. Every event on screen comes from a probe on the emulated BMC; replay reads the saved run.
- **Why:** zero cloud hours for demos; credibility with leaders ("no fake data").
- **Result (P01):** story `hello-bmc` boots the BMC in ~45 s and answers a Redfish request, live and replayed identically (screenshots compared).
- **Confirmed by Nurul (2026-10-20):** deferred items (live event feed, richer sensors) go into upcoming image rebuilds; tracked in docs/BACKLOG.md.
- **Honest limits:** emulated, not hardware; the stock board has no hardware sensors, so the "sensor" block reads the BMC's own health metrics; six console screens are still planned.

## 2026-10-20 · D-009 · USB and I²C lanes are real P02 goals
- **Decision (Nurul):** the USB and I²C lanes are the base of the project, so P02 attempts them for real (QEMU device models bridged to our emulator) instead of only evaluating them; serial lanes come first so failover is guaranteed; a "path switch on a single lane" is added as a safety net.
- **Why:** the three-lane idea is the point of the internship rebuild; an honest prototype beats a skipped feature.
- **Risk and control:** 2-day checkpoints per lane; labels stay honest (built / prototype / planned); one batched image rebuild (≈ $0.4–0.6, cap $1.2).

## 2026-10-20 · D-009 · P02 result: error reports survive cable cuts on three kinds of cable
- **What works (emulated, not hardware):** an emulated accelerator sends hardware-error reports to the BMC over serial, I²C and USB; every report is stored and checked byte for byte; cutting a cable mid-stream makes it switch to another cable in about 2.1 s (set by a 2 × 1 s detection timeout) with 0 reports missing, across serial → I²C → USB and across two paths on one I²C bus.
- **Why it matters:** this rebuilds the internship idea from public parts only and shows every hop with decoded bytes.
- **Cost:** about $0.20 of cloud time for the whole phase (builds took 17 min once, then 2–7 min).
- **Honest limits:** the I²C and USB devices are QEMU models we wrote; timings are emulated; the BMC side of each lane is brought up by the bench over SSH.
- **Evidence:** evidence/P02/README.md, REPORT.md, ADRs 0007–0010.

## 2026-10-20 · D-010 · A robustness bug found and fixed; reporting deferred until the manager is consulted
- **Finding:** one malformed answer from a device could crash the BMC's PLDM daemon (it restarts by itself after ~2 s, so the impact is a short management outage, needing a faulty or hostile device on the management bus).
- **Fix:** two bounds checks, carried as a patch in our image; proven before/after on the emulated bench (crash → no crash). Tested for this one trigger only; not fuzzed.
- **Decision (Nurul):** report upstream (OpenBMC security team, privately) after the project is complete and the manager has been asked. Gates until then: repo stays private; no details in slides or demos; drafted report kept in docs/private/ (not committed).
- **Risk accepted:** a delay leaves the upstream bug unfixed longer; the repo history already contains the trigger, so it must not become public before the report is sent.

## 2026-10-20 · D-011 · Safety Coordinator and tamper-evident evidence ledger (P03)
- **What:** an emulated accelerator error becomes a decoded Redfish log entry with the original bytes kept. A rule-based Coordinator recommends "drain" for an unrepairable memory error and holds firmware updates until a person releases the hold. Every step is written to a hash-chained ledger that an independent program verifies; edit, delete and truncate attacks are each caught and the exact entry is named.
- **Reuse:** the CPER-to-Redfish chain is upstream work still in review, carried as patches (ADR 0011); we posted nothing upstream. New: AMD decoder plugin, rules engine, ledger, verifier.
- **Honest limits:** the Coordinator only answers, nothing obeys it yet; software signing key (ADR 0013); emulated, not real hardware.
- **Cost:** about 0.95 VM hours, roughly $0.18 of a $1.2 cap.
- **Update (same day):** the BMC's own power manager now asks the Coordinator and refuses a host restart while a hold is open (ADR 0014); holds survive a Coordinator restart; the signing key file is created private. All 10 earlier demo stories were re-run on the new image and pass. Still open and stated: software key (hardware key in P06), firmware-update enforcement (P07), fail-open if the Coordinator is down.

## 2026-10-21 · D-012 · Trust: a device must prove who it is, or it is quarantined (P04)
- **What:** an emulated device must now prove who it is before the BMC accepts it. Certificate chain checked against a trust anchor the operator provisioned (not learned from the device), a fresh challenge signed with the key behind the certificate, and firmware fingerprints compared with signed known-good values. Results go to the Safety Coordinator: trusted, rejected or quarantined (the device may not be used or updated), all written to the evidence ledger.
- **Shown live (emulated, test certificates):** genuine device trusted; stolen certificate refused at the challenge; changed firmware quarantined; unknown maker refused at the certificate; two devices at once; a silent device times out without blocking the other. On the unfixed build the BMC never asks the device who it is, so nothing stops the part.
- **What the live runs found (not just claimed):** the open-source chain accepted an unknown maker even with a trust anchor provisioned (it ignored a library warning), the second device could not be verified at all (address already in use), and deadlines were microseconds. Each is fixed locally and proven. Details are in a private note; nothing was posted upstream, same rule as D-010.
- **Honest limits:** post-quantum (ML-DSA) is proven on the laptop only, not through the BMC (prototype); the Redfish ComponentIntegrity page is empty (prototype, unmerged upstream); reference values are checked on the laptop, not on the BMC; no secure provisioning channel; a few timing-sensitive lane stories need a second attempt (kept in the evidence).
- **Cost:** about 1.7 VM hours, roughly $0.32 of a $1.6 cap.

## 2026-10-21 · D-013 · Facility: leak detection and a graded response (P05)
- **What:** an emulated leak sensor makes the BMC's own detector raise a leak; the Safety Coordinator answers in grades (warning: inspect; critical: close the cooling valve and confirm it, hold risky actions such as firmware updates until a named person releases them, request a power-off). A pump failure gets a lighter answer. The BMC announces events live; everything lands in the signed ledger. The flagship story "a bad night in the rack" combines an error report, a cut cable, a copied-certificate part, a leak and an update request in one run, ending with an edited ledger line being caught.
- **Reuse:** the leak daemon is merged upstream; the Redfish leak page is an unmerged NVIDIA change (carried as a patch, prototype). New: graded response, cooling-unit simulator, two one-line web-server patches (not posted).
- **What the live runs found:** the web server's event route is off when the log-entry feature is on, and it silently drops unknown event ids; the board has no power-off unit; the first reaction to a leak was 14 s until the emulated BMC settled; late acknowledgements come from a busy host, not from the BMC's services.
- **Honest limits:** cooling unit is a simulator; power-off is a request only; Redfish leak page is a prototype; a first version of the three-lane failover story passed only 4 of 6 runs; two bench-side causes were found and fixed (6 of 6 after).
- **Cost:** about 1.6 VM hours, roughly $0.31 of a $1.6 cap.

## 2026-10-21 · D-014 · The OpenBMC reporting rules changed; route for the pldmd robustness bug (P06)
- **What changed:** since 2026-09-11 OpenBMC takes security reports as private GitHub advisories and says issues discovered with AI assistance must not use that route; they go to normal public Gerrit review instead.
- **Decision (Nurul, 2026-10-21):** option 3: first ask the OpenBMC security list one question (is a direct public Gerrit patch right for this low-severity crash?), then, if yes, submit the small fix publicly with the AI assistance stated. Nothing is sent by Claude. Timing (Nurul, 2026-10-21): the project is completed first; then it is shown to the manager; only after the manager is asked is the question sent to OpenBMC and the patch posted.
- **Effect on the gate:** once the patch is public the repo no longer needs to stay private because of this bug. The SPDM observations stay private (they concern other people's unmerged code).
- **Risk accepted:** the bug becomes public with the patch; impact is a 2-second restart needing a bad device on the management bus; no exploit details are published.

## 2026-10-22 · D-015 · Shield: how easy is it to get in, and what is lying around? (P06)
- **What:** seven checkers run against the default build and a hardened build of the emulated BMC. Every web page refused a stranger (0 of 1,123 checks open). The default build leaves IPMI-over-network on (carrying the publicly known weak default of CVE-2026-16141, unfixed upstream), never forces the factory password to change, and accepts tampered, unsigned and wrongly signed firmware packages. The hardened build removes IPMI, forces the password change and refuses bad packages. Our checklist (mapped to public guidance, not a certification): 30/100 vs 85/100.
- **What the live runs found (not just claimed):** the BMC's web setting for IPMI is read-only on this build; firmware signature checking only logs unless "field mode" is on, which this board cannot enter, so the hardened build needs a one-hunk local patch; removing IPMI breaks password changes unless the login configuration is edited too; a lost-event bug in our own stream watcher (fixed).
- **Not fixed, stated plainly:** the three-cable failover story still fails about one run in three (I²C cable discovery); handed to P08. The BMC's update manager aborted in some upload sequences: kept private under D-014.
- **Fuzzing:** two package readers, 30 minutes each, 282 million inputs, no crash (not a proof).
- **Cost:** about 2.5 VM hours, roughly $0.48 of a $1.2 cap (about 1.5 h were idle by my mistake).

## 2026-10-22 · D-016 · Lifecycle: can the rack update a device's firmware safely, and undo it by itself? (P07)
- **What:** the emulated accelerator now has two firmware banks and takes updates from the BMC's real update agent. Before anything is sent, the Safety Coordinator is asked (refused during a critical leak and for a device that failed its trust check). After the restart the new firmware must prove itself again against signed known-good values for that version; for 30 seconds the BMC watches it; if it fails or hangs the BMC puts the old firmware back by itself, checks that, and sets a hold so a person looks before the next update.
- **Measured (emulated, not hardware numbers):** staged update: the device out of service about 3 s, one-step 9-42 s (the long transfer runs while the staged device keeps working). Healthy update confirmed 3 of 3; hung firmware rolled back 3 of 3 (decision ~18 s after the hang, restored and re-checked in ~1 minute). A "soft" BMC reboot keeps the web interface dark ~67 s against ~103 s for a full reboot. Nothing is "hitless": kernel live-patching does not exist for this 32-bit ARM BMC.
- **The BMC repairs itself (prototype):** a killed or stopped Safety Coordinator and a damaged rule file or known-good-values file were repaired from a read-only copy within seconds and recorded in the ledger; the ledger itself is never repaired.
- **Open-source gaps found (not reported anywhere):** the staged-update change from Intel is still in review upstream (we carry it, unchanged except three moved hunks); the update agent at our pin reads only one old package header format, sends its cancel request to a wrong endpoint after a failed verify (private note), and has no health window or rollback at all.
- **Not done / not claimed:** the BMC's own flash image is not updated or rolled back (QEMU cannot swap banks); packages have no signature of their own at this version (the proof comes from the re-check afterwards); everything is emulated with test keys.
- **Cost:** about 0.8 VM hours, about $0.16.

