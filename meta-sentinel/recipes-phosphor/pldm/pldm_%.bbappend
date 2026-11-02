# Sentinel: (1) reject malformed (header-short) PDR records instead of crashing pldmd (local fix, patches/pldm/0001);
# (2) P03: hand received CPER events to the CPER processor (Gerrit 94552, unmerged);
# (3) P07: report firmware as Staged when it needs a manual activation (Gerrit 93800, unmerged, rebased by hand onto this pin), and read the
#     before/after update conditions from our own read-only file (fw-update-targets.json, unit names in sentinel-lifecycle);
# (4) P07a: patches/pldm/0004 makes the pre-update condition impossible to skip and gives it the package hash.
FILESEXTRAPATHS:prepend := "${THISDIR}/../../../patches/pldm:"
# P07h R3 (branch p07h-r3-pldm-series, research image only): pldm is moved from the stock pin 71b1b2b to dfb79e8, the parent of the open Gerrit
# series 96364-96367 (self-contained activation). Patches 0001-0004 are that series, unchanged; 0005-0007 are our former patches 0001-0004 re-ported on top.
# See docs/phases/P07h-hitless-research/ and evidence/P07h/R3-A12.
SRCREV = "dfb79e88936418708941ee030078dc032be20a53"
SRC_URI:append = " \
    file://0001-gerrit-96364-requester-erase-queued-requests.patch \
    file://0002-gerrit-96365-check-getstatus-after-apply.patch \
    file://0003-gerrit-96366-support-self-contained-activation.patch \
    file://0004-gerrit-96367-refresh-inventory-after-updates.patch \
    file://0005-sentinel-pdr-and-cper-ported.patch \
    file://0006-sentinel-93800-manual-activation-ported.patch \
    file://0007-sentinel-pre-condition-ported.patch \
    file://0008-sentinel-fix-name-clash-in-ported-93800.patch \
    "

EXTRA_OEMESON:append = " -Dfw-update-targets-json=/usr/share/sentinel/fw-update-targets.json"

# P07a (patch 0004): no legacy update object (it runs no conditions), refuse updates without a pre-update condition, and the package hash needs OpenSSL.
EXTRA_OEMESON:append = " -Dfw-update-legacy-update=disabled -Dfw-update-require-pre-condition=enabled"
DEPENDS:append = " openssl"
