# P07h · R1 · 01b Source log: device side (branches 1, 5, 6, 7, 8, 9, 10; approaches A1–A4, A12, A13)
Status: R1 reading only. Date accessed for every web source: **2026-10-22**. Labels: **[fact]** = the scout opened the source and it says this; **[reading]** = interpretation; **[unknown]** = not found or not opened. "Weak" marks blogs, search snippets only, or partly readable sources. Public sources only. Nothing about Dell iDRAC internals.
**Provenance: written by an upstream-scout subagent; saved by the lead without re-opening every source. Not independently re-verified by the lead; R2 re-checks the entries a decision depends on.**

## 0. Local code check (read-only, bench/.cache)
**L1 libpldm** (bench/.cache/p06/fuzz/libpldm-src; meson 0.17.0; no git metadata, so the commit is [unknown]; docs/clean-room.md cites 2b63034 for P07; same tree? [unknown])
- [fact] `enum pldm_comp_activation_methods` in include/libpldm/firmware_update.h: bit 0 automatic, 1 self-contained, 2 medium-specific reset, 3 system reboot, 4 DC power cycle, 5 AC power cycle, 6 supports ActivatePendingImage, 7 supports ActivatePendingImageSet.
- [fact] src/firmware_device/fd.c `pldm_fd_activate_firmware()` accepts ActivateFirmware only in READY_XFER and passes `self_contained` to the integrator callback `ops->activate(ctx, self_contained, &estimated_time)`. On SUCCESS or ACTIVATION_NOT_REQUIRED it moves to ACTIVATE and straight back to idle. [reading] The library has no "activation in progress" window; the device code decides what activation means.
- [fact] In the ApplyComplete path, SUCCESS_WITH_ACTIVATION_METHOD is turned into SUCCESS and the modification bits are sent as 0 ("modified activation method isn't currently handled").
- [fact] GetFirmwareParameters sends the device-level CapabilitiesDuringUpdate as 0 ("TODO defaulted to 0"). Per-component activation methods and capabilities come from the integrator.
- [fact] Command codes 0x1e/0x1f (ActivatePendingComponentImageSet/Image) are defined; no encode/decode or device handling found in src/.
- [fact] In DSP0267 1.3.0, bit 6 of the package's RequestedComponentActivationMethod means "Management Controller (MC) reset"; bit 6 of the device's ComponentActivationMethods means "supports ActivatePendingImage". [reading] Same bit index, different meaning per field; parsers must not share one enum.

**L2 pldm update agent** (bench/.cache/pldm-src, 71b1b2b675, 2026-10-15)
- [fact] fw-update/device_updater.cpp:957 always sends ActivateFirmware with `PLDM_NOT_ACTIVATE_SELF_CONTAINED_COMPONENTS`.
- [fact] applyComplete() decodes the modification bitfield but never uses it; activateFirmware() decodes estimatedTimeForActivation but never uses it, and marks the device complete as soon as the response arrives.
- [fact] package_parser.cpp:171 stores RequestedComponentActivationMethod in a tuple; nothing else reads it; fw-update/ sends no GetStatus.
- [reading] Today the update agent cannot request, wait out or check a self-contained activation. A12 cannot be tested on upstream code without changes.

**L3 In-flight upstream work (duplication check)**
- [fact] Gerrit pldm **90954** "fw-update: dynamically allocate SelfContainedActivationRequest", owner Vishnunithyasoundhar S; created 2026-06-04; NEW, patch set 8; Code-Review +1 (2026-10-09); owner approvals missing. It reads bit 1 of ComponentActivationMethods from GetFirmwareParameters and uses it for the request. https://gerrit.openbmc.org/c/openbmc/pldm/+/90954. **Overlaps A12: test or review 90954; do not write a parallel patch.**
- [fact] Other open fw-update changes (2026-10-22): 93800 (manual activation, which we carry), 93531, 92595, 89879. None handles activation-method modification or estimated time.

## 1. Definitions of "interruption" (branch 1)
- **S1 DSP0267 1.3.0**, https://www.dmtf.org/sites/default/files/standards/documents/DSP0267_1.3.0.pdf (2023-12-13). [fact] Device CapabilitiesDuringUpdate bit 2 says whether "host functionality" is reduced, possibly to inaccessible, during update; bit 4 says the device cannot enter update mode while a host OS is active. [reading] Both describe the update process; neither defines downtime at activation.
- **S2 NVMe Base Spec 2.0e** (ratified 2024-07-29), https://nvmexpress.org/wp-content/uploads/NVM-Express-Base-Specification-2.0e-2024.07.29-Ratified.pdf. [fact] MTFA is the maximum time the controller "temporarily stops processing commands" to activate; valid if the controller supports activation without reset. [reading] "Without reset" is not "without pause".
- **S3 Linux devlink reload doc**, https://docs.kernel.org/networking/devlink/devlink-reload.html. [fact] The `no_reset` limit means no reset, no downtime, no link flap, no lost configuration. Without limits, fw_activate may reset. mlx5 is the named example.
- **S4 Google Compute Engine live migration**, https://docs.cloud.google.com/compute/docs/instances/live-migration. [fact] Splits the event into source brownout, blackout (VM paused on both hosts, typically under 1 s) and target brownout. GPU VMs, TPUs, bare metal and most Confidential VMs cannot live-migrate.
- **S5 RFC 3623 Graceful OSPF Restart**, https://www.rfc-editor.org/rfc/rfc3623. [fact] Forwarding continues on entries installed before the restart while the control plane restarts; abandoned on topology change, unsupported helper, or grace-period expiry.
- **S6 Juniper unified ISSU (Junos 13.2)**, https://juniper.net/documentation/en_US/junos13.2/topics/concept/issu-oveview.html. [fact] "No disruption on the control plane" but minimal traffic disruption; needs dual Routing Engines with GRES and NSR. Weak (old release page).
- **S7 OCP GPU FW Update Spec v1.1**, https://www.opencompute.org/documents/ocp-gpu-fw-update-specification-v1-1-pdf. [fact] Separates Copy (expected not to disrupt), Arm and Activate ("usually involves a reset").
- **S8 IBM PowerVM firmware maintenance** blog (2020-06-05), https://community.ibm.com/community/user/power/blogs/chet-mehta1/2020/06/05/powervm-firmware-maintenance-overview. [fact] Four classes: concurrent, deferred, partition-deferred, disruptive. Weak (blog).
- [reading] Every public "hitless" claim limits itself to one plane or a bound: data plane only (S5, S6), a bounded pause (S2, S4), no reset (S3). This supports the R0 split into component-, control-, monitoring- and host-visible dark. A claim must name its plane and its bound.

## 2. DSP0267 activation methods: what is promised and not (branch 5, A12) — source S1
- [fact] Automatic: active as Apply completes. Self-contained: images "can immediately become the actively running" code after the activate command. Medium-specific reset: reset through the terminus's own interface (e.g. PCIe reset). System reboot, DC and AC power cycle: pending images activate at that event.
- [fact] §12.11 ActivateFirmware: the device enters ACTIVATE only if self-contained activation is requested and permitted; it "may not be able to respond to UA commands while in the ACTIVATE state". The update agent polls GetStatus within EstimatedTimeForSelfContainedActivation (seconds).
- [fact] §12.15 ActivatePendingComponentImageSet: only from IDLE and only if every component supports self-contained activation; same "may not respond" wording.
- [fact] §13.3 recommends dual banks so a power loss before ActivateFirmware leaves the running image in use (robustness, not hitless switching).
- [fact] Component CapabilitiesDuringUpdate bit 0 marks auto-apply during transfer.
- [reading] The spec promises a capability bit, a time estimate and a state machine. It does not promise uninterrupted function, state hand-over, message-boundary switching, or a stable MCTP endpoint during activation. (Keyword search of the extracted text only; a full read is pending.)

## 3. Precedents for runtime / hitless activation (A13, branch 5)
- **S9 Linux x86 microcode doc**, https://docs.kernel.org/arch/x86/microcode.html. [fact] Late loading is off by default since 5.19; uses stop_machine() to quiesce all CPUs; cannot stop NMI, SMI or MCE.
- **S10 Intel TDX runtime module update**, LKML v10 cover (2026-05-20), https://lkml.rescloud.iu.edu/2605.2/08406.html. [fact] Guests are kept but "must pause execution over an update"; runs under stop_machine; Z-stream releases only; if it fails TDs are killed and a reboot is needed. Mainline state [unknown].
- **S11 AMD SEV firmware hotload**, LKML v5 cover (2024-11-07), https://lkml.rescloud.iu.edu/2411.0/09147.html. [fact] Only when no SEV or SEV-ES guests run; caches and data fabric flushed before commit. Merge state [unknown].
- **S12 ACPI PFRU**, LKML v11 (2021-11-21), https://lkml.iu.edu/hypermail/linux/kernel/2111.2/05477.html. [fact] Platform firmware updated at runtime through Management Mode, avoiding a restart. Merged in 5.17 per press [unknown, not opened].
- **S13 OCP talk "Improving Cloud System Uptime with Runtime Firmware Update and Activation"** (Intel/Microsoft; date [unknown]), https://www.opencompute.org/wp-content/uploads/2026/07/286a8a43b503a210149ffd9b8f1049475346580c.pdf. [fact] Most systems still reboot to activate; activation "requires a System Reset"; proposes pausing VMs plus a warm reset ("Service Blip"); lists gaps: monolithic firmware, missing OS primitives.
- **S14 Caliptra Hardware Spec v1.1**, https://github.com/chipsalliance/caliptra-rtl/blob/v1.1/docs/CaliptraHardwareSpecification.md. [fact] Impactless update resets only the RISC-V core; bus targets stay active and registers/memories are kept.
- **S15 CVE-2026-5818 / GHSA-456r-gcjr-6rxq** (2026-06-23), https://osv.dev/vulnerability/CVE-2026-5818. [fact] An incorrect return-value check weakened MCU firmware verification during Caliptra hitless update (runtime 2.0.0–2.0.1, 2.1.0). [reading] A hitless activation path is security-critical; the gate (branch 9) matters.
- **S16 NVMe** (as S2). [fact] Commit action 011b activates immediately without reset; devices raise a "Firmware Activation Starting" event; an error is returned if activation would exceed MTFA.
- **S17 CXL Online FW Activation Capability ECN** (Micron; amends CXL 3.1), https://computeexpresslink.org/wp-content/uploads/2024/11/CXL-Online-FW-Activation-Capability-ECN_watermark.pdf. [fact] Online activation is optional and may run as a background command; on failure the device rolls back if possible and a cold reset may be needed. Adoption into later revisions [unknown].
- **S18 NVIDIA MFT mlxfwreset**: pages returned 404 or redirect; a search snippet said level 0 "live-Patch" is "Not Supported" in v4.26.1 LTS. [unknown] Weak.
- **S19 NVIDIA DGX H100/H200 FW update guide**, https://docs.nvidia.com/dgx/dgxh100-fw-update-guide/sequence.html. [fact] GPU tray activation needs a chassis power cycle; BMC needs a cold reset; the procedure ends in a power cycle.
- **S20 OCP GPU FW Update v1.1** (as S7). [fact] §3.1.3: activation only on explicit command; devices "may not use auto self-contained activation"; methods are AC/DC power cycle and warm reboot; disruptive downtime is minutes with an accelerator management controller, seconds without. §3.1.8: "non-disruptive" covers the copy only. §2.1: about 15 min staging plus minutes of activation.
- **S21 TI C2000 live firmware update reference design TIDUEY4**, https://ti.com/lit/pdf/tiduey4. [reading] Only figure text readable: two flash banks with a bank-select step. Weak.
- **S22 IBM PowerVM concurrent firmware** (as S8). [fact] Concurrent fixes activate with the OS running; release upgrades are disruptive. Weak.

## 4. Transport, redundant management lanes (branch 7, A3)
- **S23 DMTF DSP0236 MCTP Base 1.3.3** (2024-03-25), https://www.dmtf.org/sites/default/files/standards/documents/DSP0236_1.3.pdf. [fact] §8.16: a device on several media typically has a different EID per interface. §8.18.1: a non-bridge device has one EID per bus. §9.3.2: if a bridge has several paths to one EID, MCTP does not say how to choose; it recommends the faster medium.
- [reading] MCTP defines no failover protocol. Lane failover means a bridge re-routing the same EID or the BMC switching to the device's other EID (our P05/P06 approach). If activation resets the terminus, both lanes go dark together.
- Linux MCTP kernel docs and OpenBMC mctpd: not opened [unknown].

## 5. Device architecture, hot standby, drain, live-update research (branches 6, 8, 10; A2, A4)
- **S24 Kubernetes "Safely Drain a Node"**, https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/. [fact] drain evicts pods respecting PodDisruptionBudgets; after success "It is then safe to bring down the node."
- **S25 NetApp ONTAP manual nondisruptive upgrade**: 403 when fetched; snippet described takeover, update, giveback per HA pair. [unknown] Weak.
- **S26 Orthus**, ASPLOS 2019; PDF returned 403 [unknown]. Alibaba blog (2019-04-26), https://www.alibabacloud.com/blog/alibaba-cloud-releases-major-paper-at-asplos19_594741: [fact] claims VMM upgrade at millisecond speed without interrupting customers. Weak (vendor blog).
- **S27 Giuffrida et al.**, "Back to the Future: Fault-tolerant Live Update with Time-traveling State Transfer", USENIX LISA'13, https://www.usenix.org/conference/lisa13/technical-sessions/presentation/giuffrida. [fact] Automated state transfer that is checked across versions and can recover from errors in state-transfer code.
- **S28 Retcon** (IPSN 2024), https://researchwith.stevens.edu/en/publications/retcon-live-updates-for-embedded-event-driven-applications/. [fact] Live updates of embedded event-driven apps without reboot, using "asynchronous quiescence"; updates under 1 ms.
- **S29 Kourai & Chiba, warm-VM reboot**, DSN 2007, https://static.csg.ci.i.u-tokyo.ac.jp/papers/07/kourai-dsn2007.pdf. [reading] From the search snippet only. Weak.
- **S30 LWN, KHO and Live Update Orchestrator** (2025-08-18), https://lwn.net/Articles/1033364. [fact] KHO merged for 6.16; LUO was in review; device state preservation only partial. Relevant to A9.
- **S31 RFC 4724 BGP graceful restart**: search only [unknown].
- Patents surfaced in searches were deliberately not opened or used (clean room).

## (a) Feasibility per approach, as the sources describe it
- **A1 staged + fast rollback:** standard practice (S1 §13.3, S2 slots, S20 copy/arm/activate). Copy can be non-disruptive; activation stays dark (S19, S20). Feasible as the control; not hitless.
- **A2 device hand-over at a message boundary:** related precedents (S14 core-only reset keeps state; S2 bounded pause; S26–S28 state transfer and quiescence). No PLDM or DSP0267 concept for it. [reading] Plausible only as a device-design property; the emulator can show the orchestration, not the physics.
- **A3 redundant lanes during activation:** DSP0236 allows multiple paths and EIDs but no failover (S23). Helps control-dark only if the device's terminus survives activation. [reading] Partly feasible; does not address component-dark.
- **A4 hot-standby pair / drain:** well-known pattern (S6, S24, S4; S25 unverified). GPUs are the known exception to live migration (S4). Feasible where spare capacity and drain exist; the workload is moved, not kept.
- **A12 DSP0267 self-contained activation as a hitless path:** the spec allows non-response during ACTIVATE (§12.11); the OCP GPU spec forbids automatic self-contained activation for GPUs (S20); libpldm delegates it to a callback (L1); the upstream update agent never requests it (L2); 90954 is in review (L3). At best dark time is bounded by EstimatedTime; not hitless by spec.
- **A13 precedent study:** every runtime precedent has a quiesce/pause or a precondition: stop_machine (S9, S10), no SEV guests (S11), MTFA pause (S2), driver-dependent no_reset (S3), blackout under 1 s (S4), power cycle for GPUs (S19, S20). [reading] "Hitless" in practice means "bounded and pre-declared", never zero.

## (b) Novelty assessment draft
- **Exists:** capability declaration (DSP0267 bits, NVMe FAWR/MTFA, CXL online bit, devlink no_reset); copy/arm/activate separation (OCP GPU); dual-bank fallback; runtime patching with quiesce (microcode, TDX, SEV, PFRU); core-only reset keeping state (Caliptra); workload drain or migration (k8s, GCE); dual control-plane switchover (ISSU, graceful restart); live-update research with state transfer and validation (LISA'13, Retcon, Orthus, warm-VM reboot).
- **Seems missing** (absence in what was searched, not proof): (1) the OpenBMC update agent does not use self-contained activation, modification bits, EstimatedTime or GetStatus after activation (90954 covers only the first); (2) no public work found that measures per-plane dark time (component, control, monitoring) during a PLDM activation and gates it with attestation, a health window and rollback; (3) DSP0267 and DSP0236 have no hand-over or lane-failover semantics.
- **Honest statement:** no part is new. Any contribution is the combination: a BMC-orchestrated, measured and gated activation using standard PLDM bits, shown reproducibly in an open emulator. That is integration and measurement work, not a new mechanism. For true zero-dark device activation: nothing new from us, and it needs real hardware.

## (c) New sources for docs/clean-room.md
DMTF DSP0267 1.3.0; DSP0236 1.3.3; NVMe Base Spec 2.0e; CXL Online FW Activation Capability ECN; OCP GPU FW Update Spec v1.1; OCP runtime-firmware-update talk (opencompute.org PDF); Caliptra HW spec v1.1; OSV CVE-2026-5818; Linux docs (x86 microcode, devlink-reload); LKML covers for TDX runtime update v10, SEV hotload v5, PFRU v11; LWN 1033364; NVIDIA DGX H100 FW update guide; Google Compute live-migration page; Kubernetes drain doc; RFC 3623; Juniper ISSU 13.2 page; IBM PowerVM blog; USENIX LISA'13; Retcon IPSN 2024 page; Alibaba ASPLOS'19 blog; TI TIDUEY4; Gerrit pldm 90954. All public; patents not used.

## (d) Open questions
1. A full read of DSP0267 §9 (state machine) and GetStatus tables: does any text require function to continue during automatic activation? (so far keyword search only)
2. Engage with 90954: test it in the emulator and review it, or wait? Needs owner approvals; D-014 gates any public posting. Nurul's call.
3. Which libpldm commit is in bench/.cache/p06/fuzz/libpldm-src (0.17.0)? Same as clean-room's 2b63034?
4. Mainline status of TDX runtime update, SEV hotload, PFRU; NVIDIA mlxfwreset level-0; NetApp NDU page (403); Orthus paper body (403).
5. Was the CXL online-activation ECN folded into a later CXL release, and with what wording?
6. Per component type (fan controller, leak sensor, accelerator), which dark plane must be zero for us to use the word "hitless" at all? Needed in R2 before ranking.
7. Package bit 6 (MC reset) versus device bit 6 (ActivatePendingImage): does any OpenBMC parser mix them? (not checked)
