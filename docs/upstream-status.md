# Upstream status

| Item | Repo | Gerrit / list link | State (draft/posted/in review/merged/abandoned) | Owner contact | Notes |
|---|---|---|---|---|---|
| CVE-2026-16141 RAKP default key ('0penBmc') | openbmc/phosphor-net-ipmid | https://gerrit.openbmc.org/q/project:openbmc/phosphor-net-ipmid | **no fix found** (checked 2026-10-20: 3 open, 12 recent merged changes; none address it; closest merged: 89641 "Use cryptoMemcmp for compare in RAKP", 2026-05-04, unrelated) | – | Public CVE (CVSS 8.1 v3.1; 9.2 per one v4 source). Sentinel plan: IPMI-over-LAN off by default (P06, H5). Report any patch through OpenBMC's security process first. |
| mctpd.service lacks CAP_NET_RAW (SetupEndpoint fails on stock image) | openbmc (meta-networking mctpd recipe/unit) | – | not posted (candidate) | – | Our fix is a systemd drop-in in meta-sentinel. Needs a Gerrit/CLA check before posting. |
| pldmd crashes (SEGV) on a zero-length GetPDR response | openbmc/pldm | – | **fixed locally** (patches/pldm/0001-…, proven before/after); **upstream report not sent yet**: Nurul to send privately via OpenBMC's security process, then offer the patch | – | pldm 71b1b2b675 (OpenBMC master of 2026-10-19). No details in public places; repo is private. |
| kernel DTS: UART1/UART2 + mctp-i2c-controller on i2c9 | openbmc/linux (evb) | – | not proposed (bench configuration) | – | patches/linux/0001-… |
| QEMU `mctp-i2c-bridge` device | openbmc/qemu | – | not proposed (candidate) | Cédric Le Goater / Jian Zhang authored the base model | patches/qemu/0001-… |
| QEMU `usb-mctp` device | openbmc/qemu | – | not proposed (candidate) | – | patches/qemu/0002-… |

| CPER processor + OEM plugin API (phosphor-logging 94825–94828, 94911) | openbmc/phosphor-logging | Gerrit 94825… | carried as patches 0001–0005, `Upstream-Status: Submitted` | Patrick Williams | in review; not posted or commented by us |
| libcper C++ binding (94085) | openbmc/libcper | Gerrit 94085 | carried (tests/ir-tests.c hunk dropped) | Patrick Williams | in review |
| pldm CPER submit (94552) | openbmc/pldm | Gerrit 94552 | carried as patches/pldm/0002 | Jayanth Othayoth | in review |
| bmcweb CPER LogEntry (93952) | openbmc/bmcweb | Gerrit 93952 | carried, patchset 6 | Sandeep Kumar | in review |
| libcper C++ binding fails `-Werror=unused-function` with json-c headers on the Yocto toolchain | openbmc/libcper | – | not posted (candidate); we build with `-Dwerror=false` | – | needs Gerrit/CLA first |
| state manager veto for the Coordinator | openbmc/phosphor-state-manager | – | local only (`Upstream-Status: Inappropriate`; a generic transition-guard idea could be proposed later) | – | patches/phosphor-state-manager/0001 |
| SPDM requester chain: 93555, 80264, 92880, 80272, 80274, 80267, 80311, 80355, 80358, 82350, 81123, 83058, 83094, 84019, 94240, 94632–94634 (CHALLENGE), 95770, 95257, 95247 | openbmc/spdm | Gerrit (all open) | carried as patches/spdm 0001–0020, 0023 (`Upstream-Status: Submitted`) | NVIDIA/IBM/Qualcomm/Arm/AMI authors | nothing posted or commented by us |
| bmcweb Redfish ComponentIntegrity 88828 (ps15) | openbmc/bmcweb | Gerrit 88828 | carried as patches/bmcweb/0002 | Gary Beihl | needs the `authenticating` association spdmd does not publish |
| spdmd: second endpoint `bind()` → EADDRINUSE | openbmc/spdm | – | local fix patches/spdm/0021, proven (E10 vs E10u); **not posted**, private note | – | raise only on the existing 80355 thread, with Nurul's go |
| spdmd: chain without a provisioned authority accepted (VERIF_NO_AUTHORITY warning ignored) | openbmc/spdm | – | local fix 0026, proven by E09; **not posted**, private note | – | |
| spdmd: trust-anchor provisioning | openbmc/spdm | – | local 0022; a PDI truststore property would be needed to upstream | – | |
| spdmd: measurement-answer protection | openbmc/spdm | 84019 | observation only, private note | – | follow-ups exist |
| spdmd: PQC (95216) needs 93245, 92689, 85916 | openbmc/spdm | 95216 | not carried (E11 is emulator level) | Jino Abraham | |
| bmcweb Redfish LeakDetection + LeakDetectors 94207 (ps8), tests 94266 (ps6) | openbmc/bmcweb | Gerrit 94207, 94266 | carried as patches/bmcweb/0003, 0004; E12 reads the route live | Eric Liu (NVIDIA) | maps any active detector to Critical (no level) - observation only, not posted |
| dbus-sensors leakdetector: check event before event_read(), guard leak-event D-Bus calls | openbmc/dbus-sensors | 83809 (ps5), 92317 (ps2) | carried as patches/dbus-sensors/0001, 0002 | – | |
| dbus-sensors valve monitor | openbmc/dbus-sensors | 82574 | watched, not carried (our CDU is a simulator) | Gill | |
| bmcweb: /var/log/redfish watcher does not run when redfish-dbus-log is enabled | openbmc/bmcweb | – | local patches/bmcweb/0005; **not posted** | – | would need discussion: the D-Bus subscription path is marked non-functional upstream |
| bmcweb: Environmental message registry is not included in registries_selector.hpp | openbmc/bmcweb | – | local patches/bmcweb/0006; **not posted** | – | one-line change; could be offered upstream with Nurul's go |
| phosphor-bmc-code-mgmt: failed signature only stops activation in field mode (bmc/activation.cpp) | openbmc/phosphor-bmc-code-mgmt | - | local patches/phosphor-bmc-code-mgmt/0001 (hardened variant); **not posted** | - | design question for upstream: advisory by design? needs Nurul's go and D-014 |
| phosphor-software-manager aborts after some accepted BMC-image uploads | openbmc/phosphor-bmc-code-mgmt | - | **private finding**, not analysed, not reported | - | D-014: after the manager is asked |
| bmcweb ManagerNetworkProtocol: IPMI/SSH ProtocolEnabled read-only at our pin | openbmc/bmcweb | 95313 (NetworkProtocol refactor, Yuvakumar Selvamani, in review) | observation only | - | the brief's "IPMI toggle via Redfish" does not hold at our pin |
| phosphor-net-ipmid CVE-2026-16141 (fixed initial RAKP key) | openbmc/phosphor-net-ipmid | - | watched; no fix of ours (ADR 0025); detect + mitigate by configuration | Vernon Mauery | repo move 80540/80543 |
| pldm fw-update: report Staged / wait for manual activation | openbmc/pldm | 93800 (Abhist Chauhan, Intel; open) | carried as patches/pldm/0003 (three hunks moved by hand to pin 71b1b2b675; compiled and exercised in E20/E21); **not posted by us** | Abhist Chauhan | offer our test results to the author after the manager has been asked (D-014) |
| bmcweb: complete Staged tasks | openbmc/bmcweb | 95483 (open) | watched only; Redfish upload route not used in P07 | Abhist Chauhan | – |
| pldm legacy package decoder accepts only header format revision 1 | openbmc/pldm + libpldm | – | observation: `decode_pldm_package_header_info` pins revision FR01H, so packages made with the tool's default (format 4) are refused at our pin | – | candidate question for the pldm maintainers; nothing posted |
| pldm inventory: the device-level software object has an empty component table | openbmc/pldm | – | observation (inventory_manager.cpp creates it before parsing the table); updates must target the Component object | – | candidate question; nothing posted |
| libpldm FD: activation-method modification in ApplyComplete not handled ("isn't currently handled") | openbmc/libpldm | – | observation | Code Construct | – |
| QEMU Aspeed GPIO model ignores a data write while a pin is still an input | qemu | – | observation (bench works around it by making the line an output first) | – | candidate for the QEMU Aspeed maintainers |
| phosphor-bmc-code-mgmt: image_verify returns false instead of assert | openbmc/phosphor-bmc-code-mgmt | 95704 (Mahalakshmi Kailasam, open), 95755 (Alex Chen, open, overlapping) | investigated 2026-10-22, **not applied, not carried, nothing posted** | - | relation to our private finding plausible, not shown; handling under D-014 |
| pldm fw-update: dynamically allocate SelfContainedActivationRequest (read bit 1 of ComponentActivationMethods) | openbmc/pldm | 90954 (Vishnunithyasoundhar S, open, +1, patch set 8) | watched, **not carried**; relevant to P07h A12 (test it rather than write a parallel patch) | - | any public contact waits for D-014 |
