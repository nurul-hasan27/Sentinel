# Clean-room record

Rule: only public specifications, public code and public vendor documents are used.
No Dell internal code, documents, names, register maps or data.

| Date | Source (title + link) | Type (spec/code/doc/list post) | Used for |
|---|---|---|---|
| 2026-10-19 | OpenBMC README, meta-evb-ast2600, supported-machines.md (github.com/openbmc/openbmc) | code/doc | build flow |
| 2026-10-19 | OpenBMC dev-environment docs (github.com/openbmc/docs) | doc | QEMU command line |
| 2026-10-19 | CVE-2026-16141 on OpenCVE (app.opencve.io/cve/CVE-2026-16141) | public advisory | baseline finding |
| 2026-10-19 | Yocto SBOM manual (docs.yoctoproject.org/dev/dev-manual/sbom.html) | doc | SBOM generation |
| 2026-10-20 | OpenBMC Gerrit, project phosphor-net-ipmid (gerrit.openbmc.org) | code review site | CVE-2026-16141 fix check |
| 2026-10-20 | DEMO_SYSTEM stack docs: textual, FastAPI, React Flow, CloudEvents, OpenTelemetry file exporter, asciinema v3 manuals | public docs | P01 design |
| 2026-10-20 | bmcweb eventservice_sse.hpp (github.com/openbmc/bmcweb) | code | SSE probe design |
| 2026-10-20 | Nurul's design canvas 'Sentinel Platform · Glass-Box Demo Console' (claude.ai artifact, own work) | design | console layout and visual tokens |
| 2026-10-20 | meta-phosphor phosphor-defaults.inc (github.com/openbmc/openbmc) | code | dev-only default credentials of the emulated image |
| 2026-10-20 | phosphor-health-monitor / HealthMon D-Bus interface (github.com/openbmc/phosphor-health-monitor) | code | health metrics read by observe/sensor-read |
| 2026-10-20 | DMTF DSP0253 (MCTP serial binding), DSP0248 (PLDM platform), DSP0283 (MCTP over USB) public specs | spec | framing, CPER event class |
| 2026-10-20 | Linux kernel drivers/net/mctp/mctp-serial.c; drivers/gpu/drm/amd/include/amd_cper.h; amdgpu_cper.c; drivers/ras/amd/fmpm.c | code | lane framing; public AMD CPER section layouts |
| 2026-10-20 | github.com/jls5177/pymctp; CodeConstruct/mctp (mctpd); openbmc/libpldm; openbmc/libcper; openbmc/pldm; openbmc/qemu | code | emulator and image design |
| 2026-10-20 | Gerrit changes: phosphor-logging 94825-94828/94911/95746, pldm 94552, bmcweb 93952, openbmc-test-automation 95198, libcper 75550 | code review | upstream coordination (read only) |
| 2026-10-20 | Wireshark dissectors packet-mctp.c, packet-mctp-control.c, packet-pldm.c | code | cross-check scope |
| 2026-10-20 | DMTF DSP0237 (MCTP over SMBus/I2C), DSP0283 (MCTP over USB) public specs; Linux mctp-i2c, mctp-usb drivers and mctp-i2c-controller DT binding | spec/code | I2C and USB lanes |
| 2026-10-20 | github.com/openbmc/qemu (hw/misc/mctp-i2c-responder.c, hw/usb/dev-serial.c as template) | code | QEMU devices |
| 2026-10-20 | github.com/CodeConstruct/mctp v2.6 (mctpd.c) | code | read to understand SetupEndpoint errors |
| 2026-10-20 | Gerrit changes: phosphor-logging 94825–94828/94911/94409–94411, libcper 94085, pldm 94552, bmcweb 93952, openbmc-test-automation 95198; docs 93615 (cper-event-logs.md) | code review / design | integration plan (read only) |
| 2026-10-20 | RFC 9162 (Certificate Transparency v2); C2SP tlog-checkpoint and signed-note specs; DMTF LogEntry v1_22_0 schema | spec | ledger format; Redfish fields |

- RFC 8032 (Ed25519): public test vector used in the ledger crypto unit test (P03).

- P04 sources (all public): DMTF SPDM specs (DSP0274, DSP0275 transport mapping DSP0275/DSP0237 for MCTP), libspdm 3.8.2 / 4.0.0-rc3 and its sample certificates (BSD-3), DMTF spdm-emu f7fa183, IETF draft-ietf-rats-corim-11, Veraison corim/cocli (Apache-2.0), OpenBMC Gerrit changes listed in docs/phases/P04-trust/PATCH-FIT.md (read-only), OpenSSL 3.5.9. Test certificates only; no vendor material.

- P05 sources (all public): DMTF Redfish-Publications `mockups/public-cooling-unit` (BSD-3, shape only: resource names and fields) and DSP2064 "Redfish for Liquid Cooling Equipment"; OpenBMC Gerrit changes bmcweb 94207/94266 and dbus-sensors 83809/92317/82574 (read-only, listed in docs/phases/P05-facility/PATCH-FIT.md); QEMU `hw/gpio/aspeed_gpio.c` property names; OpenBMC leak detection design doc (CC-BY-4.0) and PDI YAMLs; meta-facebook liquid-cooled handler-unit pattern (read, no code copied). No vendor material.

- P06 sources (all public): OpenBMC repositories bmcweb (bb6b9eb), phosphor-bmc-code-mgmt (bd9b2c5), phosphor-net-ipmid, phosphor-user-manager, service-config-manager, pldm (71b1b2b675), libpldm (2b63034), meta-phosphor recipes and docs (security process, network-security-considerations, expired-password design); OpenBMC.priv (the upstream public "insecure" signing key, public file, used only as the "wrong key"); CISA/NSA "Harden Baseboard Management Controllers" information sheet (2023-06-14); NIST SP 800-193; NVD / CVE record for CVE-2026-16141; CVEProject cvelistV5; Bootlin sbom-cve-check (GPL-2.0, run as a program); LLVM libFuzzer. No vendor material, no exploit code.
- P07 sources (all public): OpenBMC repositories pldm (71b1b2b675; fw-update, docs/fw_update_configuration.md, tools/fw-update), libpldm (2b63034; firmware_device/fd.c, firmware_update.h), phosphor-bmc-code-mgmt (read for dual-image and signature behaviour), docs (designs/code-update.md pre/post conditions, bmc-boot-ready.md, bmc-service-failure-debug-and-recovery.md); Gerrit change 93800 (pldm, Intel) carried as a patch with its author and Upstream-Status; the OpenBMC list thread "Modifications in PLDM T5 flow to support SPI staged update" (2025); DMTF DSP0267 (PLDM for firmware update) as implemented by libpldm; QEMU hw/ssi/aspeed_smc.c, hw/watchdog/wdt_aspeed.c, hw/gpio/aspeed_gpio.c; NIST SP 800-193; systemd soft-reboot documentation; Linux arch/arm Kconfig (no HAVE_LIVEPATCH). No vendor material.


- P07a sources (all public, task 1): OpenBMC pldm (71b1b2b675) and our own emulator code (read); NIST SP 800-193; the P07 review (our own docs). Later tasks add: TUF specification, C2SP signed-note/tlog-checkpoint/witness specifications, IETF RFC 9019/9124 (SUIT), OCP GPU firmware update security version number text, QEMU tests for swtpm and tpm-tis-i2c. No vendor material.

- P07h R1 sources, part 1a (BMC layer; all public, accessed 2026-10-22; full list in docs/research/hitless/01a-source-log-bmc.md): systemd man pages and file-descriptor-store docs, D-Bus specification, Linux kernel Kconfig/arch files, openbmc/linux and openbmc/openbmc recipes and defconfig, openbmc/docs designs, Gerrit docs 70233/71039, bmcweb 82790, phosphor-dbus-interfaces 93903, OpenBMC list threads (2021 kexec, 2023 redundancy), QEMU Aspeed docs and models, CRIU repository. No vendor material.

- P07h R1 sources, part 1b (device side; all public, accessed 2026-10-22; full list in docs/research/hitless/01b-source-log-device.md): DMTF DSP0267 1.3.0 and DSP0236 1.3.3, NVMe Base 2.0e, CXL online firmware activation ECN, OCP GPU FW Update v1.1 and an OCP runtime-update talk, Caliptra hardware spec v1.1, CVE-2026-5818 record, Linux x86 microcode and devlink docs, LKML covers (TDX, SEV, PFRU), LWN 1033364, NVIDIA DGX firmware guide, Google Compute live-migration, Kubernetes drain, RFC 3623, Juniper ISSU page, IBM PowerVM blog, USENIX LISA'13, Retcon, Alibaba ASPLOS'19 blog, TI TIDUEY4, Gerrit pldm 90954. No vendor-internal material; patents not used.

- P08 sources (all public, accessed 2026-10-27; scout report summarised in docs/phases/P08-scale-and-power/PLAN.md section 3): openbmc/bmcweb docs/AGGREGATION.md and redfish_aggregator sources, Gerrit changes 92257, 71685, 87711, 82790; openbmc/docs designs 70233 and 71039; phosphor-dbus-interfaces State/BMC/Redundancy and Control/Failover and Control.Power.Cap; Gerrit 71535, 90113, 90114, 93903, 85852, 86196, 95775, 90569; DMTF Control v1.4.5; Prometheus OpenMetrics specification and prometheus/client_python; stackhpc/redfish_exporter, sapcc/redfish-exporter, Comcast/fishymetrics, ipmi_exporter (read only, not used); UK Carbon Intensity API terms, Ember yearly electricity data, EPA eGRID2023, GSF SCI specification (ISO/IEC 21031:2024); papers: Dynamo (ISCA 2016), Thunderbolt (OSDI 2020), arXiv 2508.14318, arXiv 2503.11901, arXiv 2201.11853, arXiv 2410.21680, Titan GPU dataset (ORNL), AcmeTrace; CodeConstruct/mctp 2.6 and 2.7 release notes and issues #165, #174, #177; Linux mctp-i2c fixes (public mailing list); QEMU issues 1174 and 1364. No employer-internal information was used.
- P08 carbon table sources (public, accessed 2026-10-27): NESO (UK National Energy System Operator) annual grid carbon intensity 2024, and US EPA eGRID2023 national average emission rate, as listed in docs/data/grid-intensity.json; GSF Software Carbon Intensity specification (ISO/IEC 21031:2024) for the method. Numbers are copied as published, with source and year.

- P09 sources (all public, accessed 2026-10-28; summarised in docs/phases/P09-closure-polish-soak/PLAN.md section 3): QEMU tests/functional/arm/test_aspeed_ast2600_buildroot_tpm.py and TPM I2C docs commit fbd945e; libtpms TpmProfile_Common.h; swtpm formula (formulae.brew.sh); openbmc list 2023-May/033404; CodeConstruct/mctp issues and CHANGELOG; kernel mctp-i2c fixes (lkml 2601.1/03569, 2601.2/01791; CVE-2026-43457); Gerrit 93800, 95483, 69991, 95772, 70233, 71535, 82790, 93903, 88948, 95150, 92257, 93930, 71685, 92596, 95216, 93245, 92689, 85916; bmcweb environment_metrics.hpp and meson.options; DMTF Control v1_8_1; promtool docs; prometheus/OpenMetrics repo and OM 2.0 spec; prometheus_client; Yocto 6.0 release notes; Bootlin sbom-cve-check; OCP marketplace AMI MegaRAC listing; openbmc-test-automation; phosphor-health-monitor design.
- P09 Stage B sources (public, 2026-10-31): CVE List V5 (cvelistV5, via sbom-cve-check) as the advisory snapshot; OpenVEX specification v0.2.0 (openvex.dev) for the statement format. No vendor-internal information.
- P09 Stage C sources (public, 2026-10-31): DMTF Redfish-Service-Validator (github.com/DMTF/Redfish-Service-Validator) as the validator the kit calls; flashrom as an example of a public flashing tool in the procedure. No vendor-internal information.
| 2026-11-01 | Meta research-cluster failure study (arxiv.org/html/2410.21680v2) | paper | console Impact model input (failure rate), assumption-labelled |
| 2026-11-01 | TRG Datacenters, NVIDIA H100 price page (trgdatacenters.com/resource/nvidia-h100-price) | web page | console Impact model input (node capital cost) |
| 2026-11-01 | CyberScoop on IBM Cost of a Data Breach 2025 (cyberscoop.com/ibm-cost-data-breach-2025/) | news | console Impact model input (breach cost, cited) |
| 2026-11-01 | DataCenterKnowledge, outages survey (datacenterknowledge.com/outages/…) | news | console Impact model context (survey share) |
| 2026-11-02 | prometheus/OpenMetrics repository (github.com/prometheus/OpenMetrics, commit b299efb0524d, Apache-2.0): spec OpenMetrics.md and src/cmd/openmetricsvalidator | spec + code | page validator in `make verify` (P09 dev. 14); spec line 142 "A MetricFamily MAY have zero or more Metrics" |
| 2026-11-02 | promtool 3.15.1 (Prometheus, Homebrew, Apache-2.0) `check metrics` docs | tool docs | page parse check (P09 dev. 14) |
| 2026-11-02 | DMTF Redfish-Service-Validator 3.1.8 (github.com/DMTF/Redfish-Service-Validator, BSD-3-Clause, installed with pip) | tool + docs | validator run in the hardware-kit full dry run (P09 dev. 37) |
| 2026-11-02 | prometheus/OpenMetrics validator and promtool (see the two rows above) used by `make verify` page checks | tool | P09 dev. 14 |

- 2026-11-02 (P07h R2): Gerrit REST pages for openbmc/pldm changes 96364, 96365, 96366, 96367, 90954, 93800 (https://gerrit.openbmc.org/changes/<n>), public, read for status and commit text only.
- 2026-11-03 (P07h R3): the patch files of openbmc/pldm changes 96364-96367 (public Gerrit, Apache-2.0) were downloaded, applied to pldm dfb79e8 as patches and built; saved copies in evidence/P07h/R3-A12. Code is used as-is, unmodified; our own re-ported patches are separate files.
