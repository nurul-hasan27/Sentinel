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
