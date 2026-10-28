# Sentinel P05: + Redfish LeakDetection (Gerrit 94207 ps8 + tests 94266 ps6, NVIDIA, unmerged) and a local patch so
# the /var/log/redfish watcher (SSE) also runs with redfish-dbus-log.
# Sentinel P04: + Redfish ComponentIntegrity (Gerrit 88828 patchset 15, unmerged).
# Sentinel P03: Redfish LogEntry with CPER links (Gerrit 93952 patchset 6; unmerged, under review: routes may be renamed).
# Upstream-Status: Submitted (except 0005: Pending). Event log entries come from D-Bus, so redfish-dbus-log is switched on.
FILESEXTRAPATHS:prepend := "${THISDIR}/../../../patches/bmcweb:"
SRC_URI:append = " file://0001-cper-logentry-93952.patch file://0002-component-integrity-88828.patch \
    file://0003-leak-detection-94207.patch file://0004-leak-detection-tests-94266.patch \
    file://0005-event-watcher-with-dbus-log.patch file://0006-register-environmental-registry.patch \
    file://0007-aggregator-url-view-lifetime.patch \
    file://0008-sentinel-hold-release-action.patch"
# 94207 adds schema symlinks (file mode 120000); plain patch cannot create them
PATCHTOOL = "git"
PACKAGECONFIG:append = " redfish-dbus-log"

# Sentinel P08 (A1): bmcweb's Redfish aggregation (meson option redfish-aggregation, default off). Satellites are registered at run time over
# POST /redfish/v1/AggregationService/AggregationSources (the REST route; the image has no entity-manager). Upstream-Status: not needed (an existing option).
EXTRA_OEMESON:append = " -Dredfish-aggregation=enabled"
# Sentinel P08: patch 0007 keeps a url_view alive while its segments are used in RedfishAggregator::aggregateAndHandle (the temporary made bmcweb crash with SIGSEGV on every forwarded
# single resource, found with a core dump and addr2line on the pin 3cccbdb48e; upstream HEAD 63a18f4 still has the same line). Upstream-Status: Pending (found, not posted: D-014).

# Sentinel P09 (A6): patch 0008 adds a Redfish OEM action POST /redfish/v1/Managers/<id>/Actions/Oem/Sentinel.ReleaseHold/ that passes the logged-in user and role to the Sentinel Coordinator
# (ApproveHoldRelease, two different users needed). Sentinel-specific. Upstream-Status: Inappropriate.
