SUMMARY = "Sentinel facility glue: leak detector configuration, handler units and Coordinator settings"
DESCRIPTION = "Entity Manager configuration for three GPIO leak detectors, the systemd handler units the leak detector starts, \
the report helper that talks to the Safety Coordinator, and the cooling-unit settings. Docs: docs/phases/P05-facility/PLAN.md."
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/Apache-2.0;md5=89aea4e17d99a7cacdbeed46a0096b10"

FILESEXTRAPATHS:prepend := "${THISDIR}/files:"
SRC_URI = " \
    file://sentinel-rack-leak.json \
    file://facility.json \
    file://sentinel-facility-report \
    file://xyz.openbmc_project.leakdetector.warning.assert@.service \
    file://xyz.openbmc_project.leakdetector.warning.deassert@.service \
    file://xyz.openbmc_project.leakdetector.critical.assert@.service \
    file://xyz.openbmc_project.leakdetector.critical.deassert@.service \
    "
S = "${UNPACKDIR}"

inherit systemd

do_install() {
    install -d ${D}${datadir}/entity-manager/configurations
    install -m 0644 ${UNPACKDIR}/sentinel-rack-leak.json ${D}${datadir}/entity-manager/configurations/
    install -d ${D}${sysconfdir}/sentinel
    install -m 0644 ${UNPACKDIR}/facility.json ${D}${sysconfdir}/sentinel/facility.json
    install -d ${D}${bindir}
    install -m 0755 ${UNPACKDIR}/sentinel-facility-report ${D}${bindir}/
    install -d ${D}${systemd_system_unitdir}
    for u in warning.assert warning.deassert critical.assert critical.deassert; do
        install -m 0644 ${UNPACKDIR}/xyz.openbmc_project.leakdetector.$u@.service ${D}${systemd_system_unitdir}/
    done
}

FILES:${PN} += " \
    ${datadir}/entity-manager/configurations \
    ${sysconfdir}/sentinel/facility.json \
    ${systemd_system_unitdir}/xyz.openbmc_project.leakdetector.*@.service \
    "
RDEPENDS:${PN} += "entity-manager dbus-sensors sentinel-daemons"
