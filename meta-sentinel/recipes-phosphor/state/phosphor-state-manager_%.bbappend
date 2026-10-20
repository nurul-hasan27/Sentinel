# Sentinel (P03 follow-up): the Safety Coordinator can veto a host reboot / chassis power cycle.
# The patch adds an optional feature that is switched on here; with the Coordinator stopped the request is allowed (fail open).
FILESEXTRAPATHS:prepend := "${THISDIR}/../../../patches/phosphor-state-manager:"
SRC_URI:append = " file://0001-sentinel-coordinator-gate.patch"
EXTRA_OEMESON:append = " -Dsentinel-coordinator-gate=enabled"
