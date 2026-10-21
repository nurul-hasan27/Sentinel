# Sentinel: (1) reject malformed (header-short) PDR records instead of crashing pldmd (local fix, patches/pldm/0001);
# (2) P03: hand received CPER events to the CPER processor (Gerrit 94552, unmerged);
# (3) P07: report firmware as Staged when it needs a manual activation (Gerrit 93800, unmerged, rebased by hand onto this pin), and read the
#     before/after update conditions from our own read-only file (fw-update-targets.json, unit names in sentinel-lifecycle).
FILESEXTRAPATHS:prepend := "${THISDIR}/../../../patches/pldm:"
SRC_URI:append = " \
    file://0001-platform-mc-reject-short-pdr-records.patch \
    file://0002-cper-submit-events-94552.patch \
    file://0003-fw-update-wait-for-manual-activation-93800.patch \
    "

EXTRA_OEMESON:append = " -Dfw-update-targets-json=/usr/share/sentinel/fw-update-targets.json"
