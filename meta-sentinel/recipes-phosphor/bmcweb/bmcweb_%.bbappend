# Sentinel P04: + Redfish ComponentIntegrity (Gerrit 88828 patchset 15, unmerged).
# Sentinel P03: Redfish LogEntry with CPER links (Gerrit 93952 patchset 6; unmerged, under review: routes may be renamed).
# Upstream-Status: Submitted. Event log entries come from D-Bus, so redfish-dbus-log is switched on.
FILESEXTRAPATHS:prepend := "${THISDIR}/../../../patches/bmcweb:"
SRC_URI:append = " file://0001-cper-logentry-93952.patch file://0002-component-integrity-88828.patch"
PACKAGECONFIG:append = " redfish-dbus-log"
