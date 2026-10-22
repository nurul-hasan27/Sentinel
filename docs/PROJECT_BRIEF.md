# Project brief — Sentinel Platform

Read this at the start of every phase. Facts below were checked on 15–16 Oct 2026.
Things move fast in OpenBMC: re-verify any fact before you build on it, and update
this file when something changes.

## 1. Why this exists
Nurul (ex-Dell Systems Software Engineering intern, summer 2026) wants to show Dell
leadership a complete, working, open-source system that:
1. rebuilds his internship idea (accelerator error reports reaching the BMC
   out-of-band, with a CPER replay simulator) **from scratch on public code only**, and
2. builds a much larger system on top: attestation, hardening, safe updates,
   cooling/leak response, rack scale, all coordinated by one decision-maker.

Leadership trusts visuals. So the system must **show its own work**: every message,
every intermediate result, every decision, live, in plain words and in engineering
detail. A fix that looks "easy" because only the final output is shown is a failure
of the demo, not of the engineering.

## 2. What success looks like
- Every feature exists as a **block** that can be composed into a **story** (see
  `docs/DEMO_SYSTEM.md`). Nurul can build his own sequence of events, change
  variables, and watch the real system respond.
- Each block has: a passing scenario test, a run bundle of real evidence, a README
  in plain and engineering language, and a status label.
- Upstream: real patches posted to OpenBMC Gerrit where it makes sense.
- A final report: "Where open BMC stacks lag, and what I built", traceable to evidence.

## 3. Feature inventory (keep these IDs everywhere)
Status at research time: E = exists in OpenBMC, P = partial, R = reuse from another
project, I = integrate existing parts, N = new.

| ID | Capability | Status |
|---|---|---|
| C1 | Emulated bench + CI | R |
| C2 | Safety Coordinator (one policy brain: allow / defer / deny actions) | N |
| C3 | Evidence ledger (hash-chained record of events, decisions, proofs) | N |
| C4 | Operator view (the web console) | I |
| S1 | MCTP over USB lane | I |
| S2 | MCTP over I²C + AMD APML lane | R |
| S3 | PLDM CPEREvent intake (class 0x07) | E |
| S4 | CPER replay simulator (fake accelerator) | P |
| S5 | Dual-lane failover | N |
| S6 | Cross-vendor CPER decode incl. AMD | P |
| S7 | CPER → Redfish LogEntry/Event | P |
| S8 | Predictive drain advisor (research) | N |
| T1 | SPDM flows incl. CHALLENGE | P |
| T2 | Many endpoints (shared socket, timeouts) | P |
| T3 | Provisioned trust anchors (no trust-on-first-use) | I |
| T4 | CoRIM reference-value store | R |
| T5 | Appraisal / trust-policy engine | N |
| T6 | Redfish ComponentIntegrity | P |
| T7 | Post-quantum (ML-DSA) via libspdm 4.0 | I |
| H1 | Redfish auth-boundary prober | P |
| H2 | Key-hygiene scanner + CVE-2026-16141 fix | R |
| H3 | Forced password change at first login | E |
| H4 | Exposure self-check | N |
| H5 | IPMI-over-LAN off by default + posture audit | I |
| H6 | Firmware-image verification fuzz suite | N |
| H7 | SBOM + daily CVE watch | R |
| L1 | PLDM firmware update (Type 5) | E |
| L2 | Staged two-pass update | P |
| L3 | Safety gate before activation | P |
| L4 | Health window + automatic rollback | P |
| L5 | Post-update attestation proof | I |
| L6 | Self-healing BMC firmware | P |
| L7 | Hitless / live-patch experiments (research) | N |
| F1 | Leak detection daemon | E |
| F2 | Redfish LeakDetection routes | P |
| F3 | Cooling unit (CDU) model | N |
| F4 | Graded leak response | P |
| F5 | Energy telemetry export (OpenMetrics) | P |
| F6 | Adaptive surge capping | P |
| F7 | Carbon accounting | N |
| A1 | Rack aggregation | E |
| A2 | Backup BMC failover | P |

## 4. Verified facts to build on (re-check before use)
Signal
- `openbmc/pldm` platform-mc decodes PLDM CPEREvent (DSP0248 v1.3.0, class 0x07) and
  writes files to `/var/cper` (`platform-mc/event_manager.cpp`). pldm supports
  `af-mctp` transport (meson option `transport-implementation`).
- OpenBMC design "CPER Event Logs" (docs/designs/cper-event-logs.md, merged 2026-08-27):
  producer → CPER Processor → phosphor-logging (event extensions `CPERProcessed`,
  `CPERRaw`, proposed in Gerrit) → bmcweb. Allows vendor-GUID plugins. Said AMD had
  not contributed; **update 2026-10-20:** AMD now contributes (`phosphor-logging/extensions/amd-event-log`, merged 2026-10-07/08; AMD engineers on pldm 94552 and bmcweb 93952). Work WITH its authors.
- `openbmc/libcper`: sections for Arm, Ampere, NVIDIA, CXL, PCIe, memory, x86 …
  no AMD. Has a `generator/` for payloads.
- Linux MCTP-over-USB host driver since 6.15; v1.1 changes queued for 7.3.
  OpenBMC kernel is `dev-6.18` (6.18.55) — check the config enables it.
- AMD APML library: github.com/amd/esmi_oob_library.
Trust
- Merged `openbmc/spdm` (last commit 2026-09-23): MCTP/TCP discovery + SPDM `Policy`
  D-Bus object (`Enabled`, `VerifyCertificate`, allowed versions/algorithms). No
  libspdm flows merged.
- **Update 2026-10-20 (P04 scout):** openbmc/spdm HEAD 25bb961; the libspdm steps (VCA, certificate, MEASUREMENTS) are still open changes (NVIDIA 80264…84019); CHALLENGE exists as two competing changes (94634 Qualcomm, 94663 AMI); the `bind()`→EADDRINUSE bug is still in 80355; libspdm tag now 4.0.0-rc3 (meta-oe pins 3.8.2); bmcweb 88828 is at patchset 15 (CI +1, no code-review votes); spdm-emu main supports `--trans MCTP_KERNEL` and `--pqc_asym`. Details: docs/phases/P04-trust/PLAN.md §3.
- April 2026 Renode E2E tests of UNMERGED Gerrit chains found: CHALLENGE missing,
  trust-on-first-use cert callback, `EADDRINUSE` on 2nd endpoint. Fixes exist on a
  contributor's local branch (Gary Beihl). NVIDIA and IBM chains run in parallel.
  Lists: openbmc 2026-April/038553 and 038603. Coordinate; don't fork.
- bmcweb: ComponentIntegrity routes in review (change 88828), not merged.
- libspdm: tag 4.0.0-rc2; `main` has ML-DSA crypto + SPDM 1.4. DMTF `spdm-emu` for responders.
Shield
- CVE-2026-16141 (phosphor-net-ipmid RAKP, CVSS 8.1, 2026-09-15): no fixed version
  listed; `auth_algo.hpp` still sets `userKey = {"0penBmc"}`. Check Gerrit first.
- openbmc-test-automation already runs DMTF Redfish Service + Protocol Validators.
- Password expiry exists in phosphor-user-manager; IPMI toggle via Redfish
  `ManagerNetworkProtocol`.
- Reuse: Bootlin `sbom-cve-check`, Yocto SPDX output, gitleaks.
- **Update 2026-10-21 (P06 scout):** CVE-2026-16141 still has no fix (NVD "Awaiting Analysis", affected bound stale; `auth_algo.hpp:119` at phosphor-net-ipmid HEAD 1d6c85f still sets the constant; sibling CVE-2026-16140; maintainer "fix in progress"; net-ipmid moving into phosphor-host-ipmid, Gerrit 80540/80543). **OpenBMC's security reporting changed on 2026-09-11:** GitHub draft security advisories; issues "discovered with AI-assistance" must not be reported that way (docs 8db3b71, fdad187; policy change 89452 open). bmcweb already enforces forced password change (ConfigureSelf only) but the default image does not expire root; code-mgmt `verify-signature` defaults on in meson but the Yocto recipe's default PACKAGECONFIG looks to leave it off (to be confirmed in P06); libpldm already has firmware-package fuzz targets; `sbom-cve-check` v1.3.5 is in OE-core. **Measured on our pin (2026-10-21): `PATCH ManagerNetworkProtocol IPMI.ProtocolEnabled` is READ-ONLY (HTTP 405 PropertyNotWritable) and srvcfg-manager exposes no service objects, so the earlier note "IPMI toggle via Redfish" does not hold here.** Signature checking in code-mgmt is advisory unless field mode is on (bmc/activation.cpp), and field mode needs the BMC updater and a u-boot environment our static-layout image lacks. Our P05 image: IPMI-over-LAN enabled, root `PasswordChangeRequired` false, ports 22/443/623/2200 + avahi. Details: docs/phases/P06-shield/PLAN.md section 3.
Lifecycle
- pldm `fw-update/`: update manager, activation, `condition_collector.hpp` with
  per-component `PreUpdateTarget` / `PostUpdateTarget` systemd targets.
- Staged two-pass flow proposed Aug 2025 (list 2025-August/037293), no merged code.
- phosphor-bmc-code-mgmt: dual image, side-switch, golden image handling.
- **Update 2026-10-22 (P07 scout + build):** staged update is now open work, not only a proposal: pldm **93800** (Intel, "wait for manual activation", open) and bmcweb **95483**; we carry 93800 (three hunks moved by hand to pin 71b1b2b675). `PreUpdateTarget`/`PostUpdateTarget` are merged (2026-08-18) and a failed pre-unit stops the update; pldmd sets no timer of its own for them. Facts measured on our pin: the agent reads packages with libpldm's legacy decoder, which accepts only header **format revision 1**; updates must go to the **Component** software object (the device-level object has an empty component table); libpldm's firmware-device responder does not handle activation-method modification; after a failed verify the agent's cancel request goes to a wrong endpoint (private note); UA_T2 (60 s) ends a transfer the device stopped asking for. Health window / rollback: nothing upstream. QEMU: ast2600-evb has one flash chip and no alternate-boot swap; the AST2600 GPIO model ignores a data write while a pin is an input. No kernel live-patching on 32-bit ARM; systemd soft-reboot is available (systemd 261). Details: docs/phases/P07-lifecycle/PLAN.md section 3, LOG.md.
Facility
- **Update 2026-10-21 (P05 scout):** the GPIO leakdetector, its PDI/event YAMLs, the Environmental registry and an EM schema are merged; Redfish LeakDetection routes are still open (bmcweb 94207 ps8 + test 94266, NVIDIA); a valve monitor is open (dbus-sensors 82574); our image has no entity-manager/dbus-sensors, no `gpio-line-names` on the evb DTS and no `/var/log/redfish` rsyslog rule. Details: docs/phases/P05-facility/PLAN.md section 3.
- Leak detection: design (2024), `dbus-sensors/src/leakdetector`, D-Bus
  `State/Leak/*`, NVIDIA SMA leak sensor. bmcweb has no LeakDetection, CoolingUnit
  or ThermalEquipment routes yet (checked 2026-10-15). Pump/Valve event YAMLs exist.
- Power-cap D-Bus interfaces, telemetry service, EnvironmentMetrics exist. No
  OpenMetrics/Prometheus endpoint found.
Scale
- bmcweb satellite aggregation exists (prefix based, off by default; docs/AGGREGATION.md).
- `BMCRedundancy` D-Bus interface exists; 2023 active/passive idea was exploration only.
Bench (checked 2026-10-16 against QEMU master)
- QEMU `ast2600-evb` exists; AST2600 model has EHCI USB controllers.
- QEMU has NO upstream MCTP-over-I²C endpoint model; Aspeed docs list the MCTP
  (PCIe VDM) controller as missing. MCTP over serial (kernel `mctp-serial`, QEMU UART
  ↔ host socket) is the dependable first lane.
- Wireshark has MCTP, MCTP-control and PLDM dissectors → use `tshark` to cross-check
  our byte decoders.
- bmcweb has a Redfish EventService SSE stream (`eventservice_sse.hpp`) → live events.
- openbmc-build-scripts has QEMU boot + robot test scripts to reuse.

## 5. Constraints
- Cloud Linux host does the heavy work (OpenBMC docs suggest 8 threads, 16 GB RAM,
  200 GB disk for full builds). The owner's MacBook Air M1 (8 GB) only views,
  records and edits text.
- Everything is emulated. Never present emulated timings as hardware results.
- OpenBMC contributions need Gerrit, DCO sign-off and possibly a CLA. Check the
  current contribution rules before the first patch.
- Budget matters: cloud hours are paid by Nurul.

## 6. Out of scope unless Nurul asks
- Real Dell hardware, iDRAC code, anything under NDA.
- Production packaging for a vendor.
- Publishing vulnerability details before a fix.
