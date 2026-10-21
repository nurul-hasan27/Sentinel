# Sentinel P05: only the leak detector from dbus-sensors (fan/psu/adc/... sensors have no hardware on the emulated board).
# Two small unmerged fixes: check the event before event_read(), guard the leak-event D-Bus calls (Gerrit 83809, 92317).
# Upstream-Status: Submitted. Drop the patches as the SRCREV picks them up.
FILESEXTRAPATHS:prepend := "${THISDIR}/../../../patches/dbus-sensors:"
SRC_URI:append = " file://0001-leakdetector-83809.patch file://0002-leakdetector-92317.patch"
PACKAGECONFIG = "leakdetector"
