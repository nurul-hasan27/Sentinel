# Sentinel: reject malformed (header-short) PDR records from a terminus instead of crashing pldmd.
# The patch lives in the repo's patches/pldm/ (single source of truth).
FILESEXTRAPATHS:prepend := "${THISDIR}/../../../patches/pldm:"
SRC_URI:append = " file://0001-platform-mc-reject-short-pdr-records.patch"
