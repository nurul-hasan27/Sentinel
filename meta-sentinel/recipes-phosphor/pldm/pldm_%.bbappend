# Sentinel: (1) reject malformed (header-short) PDR records instead of crashing pldmd (local fix, patches/pldm/0001);
# (2) P03: hand received CPER events to the CPER processor (Gerrit 94552, unmerged).
FILESEXTRAPATHS:prepend := "${THISDIR}/../../../patches/pldm:"
SRC_URI:append = " \
    file://0001-platform-mc-reject-short-pdr-records.patch \
    file://0002-cper-submit-events-94552.patch \
    "
