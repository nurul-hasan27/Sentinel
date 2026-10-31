# Reuse register

Every component we depend on or chose not to use. Update before writing new code.

| Date | Need | Candidate (repo / commit / version) | License | Decision (reuse/modify/integrate/new) | Why | Our changes (patch path) | Phase |
|---|---|---|---|---|---|---|---|
| 2026-10-19 | Board target | openbmc/openbmc meta-evb-ast2600 | Apache-2.0 | reuse | Upstream target, no changes | – | P00 |
| 2026-10-19 | Image build | Yocto + obmc-phosphor-image (wrynose) | MIT/various | reuse | Official flow | – | P00 |
| 2026-10-19 | Emulator | QEMU `-M ast2600-evb` | GPL-2.0 | reuse | Upstream | – | P00 |
| 2026-10-19 | SBOM | Yocto create-spdx | MIT | reuse (accepted) | Built in | – | P00 |
| 2026-10-19 | Custom layer | meta-sentinel | Apache-2.0 | new (accepted) | Holds our bbappends/patches | – | P00 |
| 2026-10-20 | Orchestrator runtime | textual, fastapi, uvicorn, websockets, pydantic, jsonschema, PyYAML, asyncssh, pytest | MIT/BSD/Apache | reuse (accepted) | verified arm64 wheels on Py 3.14 | – | P01 |
| 2026-10-20 | QMP client | qemu.qmp 0.0.6 | GPL-2.0 (LICENSE_GPL2 in package) | reuse (accepted; used as a library, not redistributed) | official asyncio client | – | P01 |
| 2026-10-20 | Console | @xyflow/react, react, vite, typescript, lucide-react, playwright | MIT/ISC/Apache | reuse (accepted) | builds on Node 24 | – | P01 |
| 2026-10-20 | Terminal recording | asciinema cast v3 format | Apache-2.0 | reuse (accepted) | store terminal run in bundle | – | P01 |
| 2026-10-20 | Trace schema | sentinel.trace/v1 (maps to CloudEvents / OTel logs) | – | new (accepted) | no standard carries plain+engineering text per hop | – | P01 |
| 2026-10-20 | Redfish events / probes | busctl, journalctl (bmcweb SSE NOT used: 404 on our image) | LGPL | reuse | present in image; SSE deferred | – | P01 |
| 2026-10-20 | HTTP client for the Redfish probe | httpx | BSD-3 | reuse (accepted) | async, already pinned in requirements.lock | – | P01 |
| 2026-10-20 | BMC health metrics | phosphor-health-monitor (xyz.openbmc_project.HealthMon, Metric.Value) | Apache-2.0 | reuse | present in image; read via busctl | – | P01 |
| 2026-10-20 | MCTP serial framing, control, PLDM layers | pymctp 0.4.0 (jls5177) | MIT | dev-only oracle (framing NOT reused: no byte-stuffing/length; see P02 LOG T2) | avoids writing framing; FCS order to be golden-tested | – | P02 |
| 2026-10-20 | PLDM CPER event encode (oracle) | libpldm (openbmc) | Apache-2.0 | reuse as test oracle on VM (accepted) | no Python bindings; macOS build needs shims | – | P02 |
| 2026-10-20 | CPER generation | libcper cper-generate | Apache-2.0 | not used (random fields); libcper used as decoder oracle instead (ADR 0008) | | – | P02 |
| 2026-10-20 | AMD CPER sample | Linux amd_cper.h, amdgpu_cper.c | MIT / GPL-2.0 | new builder from public layouts (accepted) | no public AMD CPER generator; libcper 75550 abandoned | – | P02 |
| 2026-10-20 | BMC MCTP/PLDM stack | mctp tools + mctpd 2.6, pldm/pldmtool | GPL-2.0 / Apache-2.0 | integrate via IMAGE_INSTALL (accepted) | not in image today | patches/linux (UART DTS) | P02 |
| 2026-10-20 | Packet cross-check | tshark (Wireshark 4.6.9, Mac brew) | GPL-2.0+ | reuse (accepted) | MCTP + PLDM header dissectors; no CPER | – | P02 |
| 2026-10-20 | MCTP over I2C QEMU model | openbmc/qemu hw/misc/mctp-i2c-responder.c | GPL-2.0+ | evaluate (accepted) | only in OpenBMC QEMU fork | – | P02 |
| 2026-10-20 | MCTP-over-I2C QEMU model | openbmc/qemu hw/misc/mctp-i2c-responder.c (merged 2026-08) | GPL-2.0+ | modify (subtype `mctp-i2c-bridge` + small base patch) (accepted) | only OpenBMC's fork has it | patches/qemu/0001-mctp-i2c-bridge.patch | P02 |
| 2026-10-20 | MCTP-over-USB QEMU device | none upstream; template qemu hw/usb/dev-serial.c | GPL-2.0+ | new (`usb-mctp`) (accepted) | DSP0283 interface per kernel mctp-usb.c | patches/qemu/0002-usb-mctp-device.patch | P02 |
| 2026-10-20 | Packet decoding oracle | libcper cper-convert, tshark 4.6.9 | Apache-2.0 / GPL-2.0+ | reuse as test oracles (accepted) | independent checks | – | P02 |
| 2026-10-20 | pldm robustness | openbmc/pldm 71b1b2b675 | Apache-2.0 | modify (2 bounds checks) (accepted) | crash on malformed GetPDR answer | patches/pldm/0001-platform-mc-reject-short-pdr-records.patch | P02 |
| 2026-10-20 | CPER processor daemon | phosphor-logging 94825–94828, 94911 (Patrick Williams) | Apache-2.0 | integrate: carry as patches (accepted) | in review, close to merge; do not write our own | patches/phosphor-logging/ | P03 |
| 2026-10-20 | libcper C++ binding | libcper 94085 (Patrick Williams) | Apache-2.0 | integrate: carry patch (accepted) | processor dependency, in review | patches/libcper/ | P03 |
| 2026-10-20 | pldm → processor hand-off | pldm 94552 (Jayanth Othayoth) | Apache-2.0 | integrate: carry patch (accepted) | in review | patches/pldm/ | P03 |
| 2026-10-20 | Redfish CPER LogEntry | bmcweb 93952 (Sandeep Kumar) | Apache-2.0 | integrate: carry pinned patchset (accepted) | in review, CR-1, will change | patches/bmcweb/ | P03 |
| 2026-10-20 | Tamper-evident log format | RFC 9162 hashing, C2SP tlog-checkpoint/signed-note, Ed25519 via OpenSSL | spec / Apache-2.0 | align + new code (accepted) | no suitable small implementation | – | P03 |
| 2026-10-20 | Policy engine | none (OPA/Cedar too heavy); own JSON rules engine | – | new (accepted) | flash budget | – | P03 |
| 2026-10-20 | AMD GPU CPER section decoder | public `amd_cper.h` layout; phosphor-logging OEM plugin API | Apache-2.0 / spec | new plugin (accepted) | no upstream AMD decoder in OpenBMC | daemons/sentinel-cper-amd | P03 |
| 2026-10-20 | Ledger verifier crypto | Python `cryptography` (Ed25519) | Apache-2.0/BSD | reuse (accepted) | independent of the C++ writer | orchestrator/sentinel/ledger_verify.py | P03 |
| 2026-10-20 | C++ unit tests | GoogleTest | BSD-3 | reuse (accepted) | standard | daemons/*/test | P03 |
| 2026-10-20 | Host power veto | phosphor-state-manager pre-transition check pattern | Apache-2.0 | modify (small patch) (accepted) | enforcement point already exists upstream | patches/phosphor-state-manager/ | P03 |
| 2026-10-20 | SPDM requester daemon + flows | openbmc/spdm 25bb961 + NVIDIA chain (80264…84019), 94634 CHALLENGE, 95257/95258 timeouts | Apache-2.0 | integrate: carry as patches (accepted) | only implementation; do not write a competing spdmd (carried: 0001–0020 incl. 95257, 0023 = 95247; NOT carried: 95258, 95771, 95259/60, 95995) | patches/spdm/ | P04 |
| 2026-10-20 | Endpoint bind fix | Matt Johnston's advice on list 038554 | Apache-2.0 | modify: local patch (accepted) | second endpoint gets EADDRINUSE | patches/spdm/ | P04 |
| 2026-10-20 | Trust anchors | libspdm `PEER_PUBLIC_ROOT_CERT`; 92689 loader idea | BSD-3 / Apache-2.0 | new (small) (accepted) | Policy has no truststore | meta-sentinel | P04 |
| 2026-10-20 | Reference values | veraison cocli / corim, IETF corim draft | Apache-2.0 | reuse on host + new compiled form (accepted) | too large for BMC | orchestrator/sentinel/corim.py | P04 |
| 2026-10-20 | Appraiser | Veraison da-spdm concepts | Apache-2.0 | new (inside Coordinator) (accepted) | one decision-maker | daemons/ | P04 |
| 2026-10-20 | ComponentIntegrity | bmcweb 88828 (+95995) | Apache-2.0 | integrate: carry 88828 only (accepted) | in review; follow-ups conflict | patches/bmcweb/ | P04 |
| 2026-10-20 | SPDM responder | DMTF spdm-emu, libspdm 4.0.0-rc3 | BSD-3 | reuse (accepted) | identities via cert dirs | emulators/spdm | P04 |
| 2026-10-20 | PQC | libspdm 4.0.0-rc3 ML-DSA, spdmd 95216 | BSD-3 / Apache-2.0 | NOT carried (accepted) | needs 93245, 92689, 85916; E11 is emulator level | – | P04 |
| 2026-10-21 | SPDM test devices | DMTF spdm-emu + libspdm sample certificates | BSD-3 | reuse; two small patches (accepted) | identities for genuine/stolen/tampered/unknown | emulators/spdm, patches/spdm-emu | P04 |
| 2026-10-21 | CoRIM tooling | Veraison cocli 0.1.0 (go install) | Apache-2.0 | reuse (accepted) | build/verify CoRIM on the host | orchestrator/sentinel/corim.py | P04 |
| 2026-10-21 | Pre-CHALLENGE and no-bind-fix image variants | the same carried patches, subsets | – | new build switch (accepted) | honest "bug vs fix" | meta-sentinel spdm bbappend | P04 |
| 2026-10-21 | Local spdmd fixes | own patches 0021 (no bind), 0022 (anchors), 0024 (compile compat), 0025 (RTT), 0026 (unanchored = failure) | Apache-2.0 | new local patches (accepted) | found by running it | patches/spdm | P04 |
| 2026-10-21 | Leak detection daemon | dbus-sensors `leakdetector` (Jagpal Singh Gill), PDI State/Leak, EM `leak_detector.json` | Apache-2.0 | reuse (done: carried with two fixes, E12) | merged; config only | meta-sentinel | P05 |
| 2026-10-21 | Redfish LeakDetection | bmcweb Gerrit 94207 + test 94266 (Eric Liu, NVIDIA) | Apache-2.0 | integrate: carry as patches (done: E12 reads the route) | in review; do not write a competing route | patches/bmcweb/ | P05 |
| 2026-10-21 | CDU model | DMTF Redfish-Publications `public-cooling-unit` mockup, DSP2064 | BSD-3 | reuse as the shape of the simulator (done, ADR 0022) | static mockup; we add behaviour | emulators/cdu | P05 |
| 2026-10-21 | Valve monitor | dbus-sensors 82574 (Gill) | Apache-2.0 | watch, not carried (decided) | avoid duplicating | – | P05 |
| 2026-10-21 | Graded-response pattern | meta-facebook `mf-fb-liquid-cooled` handler units | MIT (scripts UNVERIFIED) | integrate the pattern, code fresh (done, ADR 0020) | no code copied | daemons/sentinel-coordinator | P05 |
| 2026-10-21 | Redfish event path | rsyslog rule `/var/log/redfish` (pattern of meta-intel-openbmc), Environmental registry | Apache-2.0 / DMTF | modify config + two local bmcweb patches (done, ADR 0021) | bmcweb sources events from this file | meta-sentinel | P05 |
| 2026-10-21 | GPIO injection | QEMU aspeed_gpio QOM properties (qom-set) | GPL-2.0 | integrate (verified in spike, ADR 0019) | fastest path to a real edge | bench/ | P05 |
| 2026-10-21 | Auth-boundary prober | bmcweb privilege registry + `.privileges()` map; DMTF Redfish-Protocol-Validator (baseline) | Apache-2.0 / BSD-3 | new tool over upstream data (done, ADR 0024) | nothing upstream sweeps all routes by role | shield/ | P06 |
| 2026-10-21 | Secret scan | gitleaks (MIT) + custom OpenBMC rules; trufflehog only as an external binary (AGPL) | MIT | new in-house rules; gitleaks not installed (done, ADR 0025) | tools do not know OpenBMC defaults | shield/ | P06 |
| 2026-10-21 | Forced password change | bmcweb ConfigureSelf-only path, user-manager `sp_lstchg==0`, OTA `test_bmc_expire_password.robot` | Apache-2.0 | modify: one image step (done, ADR 0023) | feature exists, default image does not use it | meta-sentinel | P06 |
| 2026-10-21 | IPMI-over-LAN off | `phosphor-no-ipmi-rmcp.inc`, Redfish IPMI.ProtocolEnabled | Apache-2.0 | reuse the idea at image level (done, ADR 0023; needed a PAM edit too) | existing distro switch | meta-sentinel | P06 |
| 2026-10-21 | Image signature check | code-mgmt `verify-signature` option | Apache-2.0 | modify: enabled + one-hunk enforcement patch in the hardened variant (done, ADR 0023) | default recipe leaves it off (to confirm) | meta-sentinel | P06 |
| 2026-10-21 | Fuzzing | libpldm fuzz targets (`tests/fuzz`), LLVM libFuzzer | Apache-2.0 / Apache-2.0 | reuse + new harness for pldm `package_parser.cpp`; MANIFEST target cut (done, ADR 0026) | targets exist for libpldm only | bench/fuzz | P06 |
| 2026-10-21 | SBOM CVE scan | Bootlin sbom-cve-check (GPL-2.0, run as a tool) + CVEProject cvelistV5 | GPL-2.0 / CC0 | reuse + adapter (done, ADR 0027) | already in OE-core, fits the laptop | shield/ | P06 |
| 2026-10-21 | Posture checklist | CISA/NSA "Harden BMCs" info sheet (2023-06-14), OpenBMC security docs | public | new score mapped to public sources (done) | no CIS/OCP/DMTF BMC standard found | shield/ | P06 |
| 2026-10-22 | PLDM Type 5 update agent | openbmc/pldm `fw-update/` (71b1b2b675) | Apache-2.0 | reuse (done) | complete flow in our pin; goes only through the component object; package header format 1 only (legacy decoder) | – | P07 |
| 2026-10-22 | PLDM Type 5 firmware device | libpldm `firmware_device/fd.c` (`pldm_fd_*`, ABI testing) | Apache-2.0 OR GPL-2.0+ | integrate: ctypes wrapper over a C shim (done, ADR 0028) | merged, tested, fuzzed; no activation-method modification support | emulators/accelerator | P07 |
| 2026-10-22 | Update package builder | pldm `tools/fw-update/pldm_fwup_pkg_creator.py` | Apache-2.0 | reuse (done) | valid DSP0267 packages (needs the pip package `bitarray`, dev-only) | – | P07 |
| 2026-10-22 | Staged two-pass update | pldm Gerrit 93800 (Abhist Chauhan, open); bmcweb 95483 (open) | Apache-2.0 | integrate: carry patch (done, ADR 0029; three hunks moved by hand to our pin) | in flight upstream; do not fork | patches/pldm | P07 |
| 2026-10-22 | Safety gate hook | pldm Pre/PostUpdateTarget (merged 2026-08-18) | Apache-2.0 | reuse (done); unit content is new (ADR 0029) | exact hook needed | meta-sentinel | P07 |
| 2026-10-22 | Health window + rollback | – (nothing upstream) | – | new (done, ADR 0030; shell program + Coordinator records) | – | meta-sentinel sentinel-lifecycle, daemons/sentinel-coordinator | P07 |
| 2026-10-22 | Self-healing | systemd Restart=, state-manager Quiesced, rwfs reset (merged) + golden copy of Sentinel config (new) | Apache-2.0 | reuse + new (done, ADR 0031) | no image-repair flow upstream | meta-sentinel | P07 |
| 2026-10-22 | Hitless experiments | systemd soft-reboot (oe-core); kernel livepatch not available on arm32 | LGPL-2.1+ / – | new measurement (done, ADR 0032) | research only | bench | P07 |
| 2026-10-22 | Release manifest, approvals, checkpoints | TUF threshold/revocation model, C2SP signed-note/checkpoint/witness, SUIT/OCP SVN (concepts) | various open specs | proposed: new small Ed25519 formats following them | no PLDM package signing standard | – | P07a |
| 2026-10-22 | Hitless research sources | to be listed in R1 | – | proposed (reading) | – | – | P07h |
| 2026-10-22 | Peer BMC (P07h A6 / P08 A2) | IBM redundant-BMC work: openbmc/docs 70233, 71039; bmcweb 82790; phosphor-dbus-interfaces 93903 and merged Redundancy/Failover interfaces | Apache-2.0 / CC-BY-4.0 | reuse, do not duplicate (proposed) | active upstream work; failover needs matching code versions | – | P07h, P08 |
| 2026-10-23 | Release list, activation permit, hold approvals, ledger witness (P07a) | formats designed by us following TUF (threshold/revocation ideas), C2SP signed-note/tlog-checkpoint/witness, RFC 9162, SUIT/OCP SVN (concepts); no code taken | – | new, small, Ed25519; decisions ADR 0034-0038 | no standard for PLDM package signing or two-person hold release | – | P07a |
| 2026-10-23 | Thermal plant and pretend host (P07a H1) | none: a model of ours; public evidence about real boards in docs/research/hitless/01a-source-log-bmc.md | – | new (a model, not physics) | nothing upstream | – | P07a |
| 2026-10-25 | Blind-window preparation and catch-up (P07a H1): Coordinator `blindwindow.cpp`, cooling-unit `/sim/events`, rule `leak-blocks-bmc-restart` | none: built on our rules, ledger and the cooling-unit simulator; the idea that a redundant BMC could cover the window is IBM's open RBMC work (see the peer-BMC row), not used here | – | new | nothing upstream | – | P07a |
| 2026-10-27 | Rack aggregation (P08 A1) | bmcweb `redfish-aggregation` option and AggregationSources REST route (docs/AGGREGATION.md; open fixes 92257, 71685, 87711) | Apache-2.0 | integrate (proposed) | nothing upstream; we do not carry 92257 | – | P08 |
| 2026-10-27 | Backup-BMC failover prototype (P08 A2) | merged PDI `State/BMC/Redundancy`, `Control/Failover`; design text of openbmc/docs 70233 and 71039 (CC-BY-4.0); IBM RBMC app 71535 is open and not used | Apache-2.0 / CC-BY-4.0 | reuse the interfaces and the published design; new network-heartbeat prototype (proposed) | none | – | P08 |
| 2026-10-27 | OpenMetrics exporter (P08 F5) | none on OpenBMC; prometheus/client_python parser as the test oracle (Apache-2.0, needs the owner's OK to install) | Apache-2.0 | new exporter, integrate the parser for tests (proposed) | none | – | P08 |
| 2026-10-27 | Surge capping (P08 F6) | `Control.Power.Cap` interface; DMTF Control v1.4.5; open pldm 85852 and bmcweb 86196 watched, not carried | Apache-2.0 / BSD-3 | integrate the interface, new policy (proposed) | none | – | P08 |
| 2026-10-27 | Carbon accounting (P08 F7) | UK Carbon Intensity (CC BY 4.0), Ember (CC BY 4.0), EPA eGRID; GSF SCI spec (ISO/IEC 21031:2024) | CC BY 4.0 / public domain | new calculator with an attributed static table (proposed) | none | – | P08 |
| 2026-10-27 | Drain advisor research (P08 S8, stretch) | public papers (Delta, ByteDance, Titan, Meta RSC) and AcmeTrace (CC BY 4.0) | various | new, research only (proposed) | none | – | P08 |
| 2026-10-28 | TPM-held ledger key (P09 A2) | QEMU `tpm-tis-i2c` on ast2600-evb with swtpm (QEMU tests/functional/arm/test_aspeed_ast2600_buildroot_tpm.py); swtpm 0.10.2 (BSD-3-Clause); libtpms (EdDSA compiled out); meta-security tpm2 packages | BSD-3 / GPL-2.0 (QEMU) | integrate devices, new sealing code (decided, Stage A) | none | – | P09 |
| 2026-10-28 | mctp-i2c kernel fixes and mctpd stall (P09 A3/A4) | kernel net-next mctp-i2c fixes (ae4744e173fa, CVE-2026-43457), CodeConstruct/mctp #177/#174/#165 (open) | GPL-2.0 / Apache-2.0 | modify (backport if missing), new diagnosis and QEMU bridge reset command (decided, Stage A) | none | – | P09 |
| 2026-10-28 | Pending activation across reboot (P09 A1, F4) | pldm 93800 and bmcweb 95483 (open, no reboot persistence), phosphor-bmc-code-mgmt serialize.cpp | Apache-2.0 | new marker and boot unit (decided, Stage A) | none | – | P09 |
| 2026-10-28 | Standby-first BMC update (P09 A5, E39b) | RBMC design 70233, 71535 (stalled), PDI State/BMC/Redundancy | Apache-2.0 | new flow reusing PDI names (decided, Stage A) | none | – | P09 |
| 2026-10-28 | Redfish identity for hold release (P09 A6) | bmcweb privilege model (runs as root), sd-bus sender credentials, bmcweb 88948 (open) | Apache-2.0 / LGPL | new OEM action and unit-based caller check (decided, Stage A) | none | – | P09 |
| 2026-10-28 | Monitoring validation (P09 A7) | promtool, prometheus/OpenMetrics validator, prometheus_client 0.26.0; bmcweb environment_metrics.hpp, Control.Power.Cap, Control v1_8_1 | Apache-2.0 / BSD | integrate (decided, Stage A) | none | – | P09 |
| 2026-10-28 | CVE triage (P09 B5) | sbom-cve-check, vex.bbclass, OpenVEX, Yocto 6.0 | GPL-2.0 / MIT | reuse (decided, Stage A) | none | – | P09 |
| 2026-10-28 | Soak and footprint (P09 B4) | oe-core buildhistory/buildstats, phosphor-health-monitor, openbmc-test-automation stress/ac-cycle/pdu | Apache-2.0 | reuse plus thin recorder (decided, Stage A) | none | – | P09 |

| 2026-10-30 | Stage A changes against the plan (P09) | lane recovery: new `sentinel-lane-watch` daemon (ADR 0048) and the reset moved into the Python emulator instead of the QEMU bridge; power: new `sentinel-power-sensors` daemon (ADR 0047); promtool / OpenMetrics validator **not integrated** (prometheus_client parser only) | – | new, as listed; validators open | none | – | P09 |
| 2026-10-31 | Soak and footprint, CVE triage (P09 B4-B5, as built) | Bootlin sbom-cve-check (used), OpenVEX spec (used for the output format); NOT used: vex.bbclass, buildhistory, phosphor-health-monitor, openbmc-test-automation | MIT / Apache-2.0 | integrate scanner; new thin recorder (blocks/observe/soak-record) and bench/vex-build.py |
