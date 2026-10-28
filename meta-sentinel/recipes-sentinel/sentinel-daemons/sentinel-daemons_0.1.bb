SUMMARY = "Sentinel Safety Coordinator, evidence ledger and AMD CPER decoder plugin"
DESCRIPTION = "C++ daemon (rules engine + hash-chained, signed evidence ledger) and a phosphor-logging CPER decoder plugin for the AMD GPU error section."
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/Apache-2.0;md5=89aea4e17d99a7cacdbeed46a0096b10"

# The sources live in this repository (daemons/), next to the layer.
FILESEXTRAPATHS:prepend := "${THISDIR}/../../..:"
SRC_URI = "file://daemons"
S = "${UNPACKDIR}/daemons"

DEPENDS = " \
    boost \
    dbus \
    nlohmann-json \
    openssl \
    phosphor-dbus-interfaces \
    phosphor-logging \
    sdbusplus \
    systemd \
    "

inherit meson pkgconfig systemd

EXTRA_OEMESON = " \
    -Ddaemon=enabled \
    -Dplugin=enabled \
    -Dtests=disabled \
    -Dwerror=false \
    "

SYSTEMD_SERVICE:${PN} = "sentinel-coordinator.service sentinel-peer.service sentinel-exporter.service sentinel-power-sensors.service"

FILES:${PN} += " \
    ${sysconfdir}/sentinel \
    ${libdir}/phosphor-logging/cper-decoders \
    ${datadir}/dbus-1/system.d \
    "
# the decoder plugin is a runtime-loaded shared module, not a development symlink
INSANE_SKIP:${PN} += "dev-so"
RDEPENDS:${PN} += "phosphor-logging"
