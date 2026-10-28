SUMMARY = "Sentinel firmware lifecycle: update gate, post-update attestation, health window with rollback, BMC-controlled device reset"
DESCRIPTION = "Small shell programs and systemd units around the PLDM update agent (pldmd): a PreUpdateTarget gate that asks the Safety \
Coordinator, a PostUpdateTarget check that re-attests the device, a health window that rolls back an unhealthy update, and the helper that \
resets the device so staged firmware takes effect. Docs: docs/phases/P07-lifecycle/PLAN.md and ADRs 0028-0032."
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/Apache-2.0;md5=89aea4e17d99a7cacdbeed46a0096b10"

FILESEXTRAPATHS:prepend := "${THISDIR}/files:"
SRC_URI = " \
    file://lifecycle.sh \
    file://lifecycle.conf \
    file://fw-update-targets.json \
    file://sentinel-update-gate \
    file://sentinel-update-attest \
    file://sentinel-update-window \
    file://sentinel-device-reset \
    file://sentinel-update-task-watch \
    file://sentinel-heal \
    file://sentinel-heal.service \
    file://sentinel-update-resume \
    file://sentinel-update-resume.service \
    file://sentinel-update-gate@.service \
    file://sentinel-update-attest@.service \
    "
S = "${UNPACKDIR}"

inherit systemd
SYSTEMD_SERVICE:${PN} = "sentinel-heal.service sentinel-update-resume.service"
SYSTEMD_AUTO_ENABLE:${PN} = "enable"

do_install() {
    install -d ${D}${libdir}/sentinel ${D}${bindir} ${D}${sysconfdir}/sentinel ${D}${datadir}/sentinel ${D}${systemd_system_unitdir}
    install -m 0644 ${UNPACKDIR}/lifecycle.sh ${D}${libdir}/sentinel/lifecycle.sh
    install -m 0644 ${UNPACKDIR}/lifecycle.conf ${D}${sysconfdir}/sentinel/lifecycle.conf
    install -m 0644 ${UNPACKDIR}/fw-update-targets.json ${D}${datadir}/sentinel/fw-update-targets.json
    for b in sentinel-update-gate sentinel-update-attest sentinel-update-window sentinel-device-reset sentinel-update-task-watch sentinel-heal sentinel-update-resume; do
        install -m 0755 ${UNPACKDIR}/$b ${D}${bindir}/$b
    done
    install -m 0644 ${UNPACKDIR}/sentinel-update-gate@.service ${D}${systemd_system_unitdir}/
    install -m 0644 ${UNPACKDIR}/sentinel-update-attest@.service ${D}${systemd_system_unitdir}/
    install -m 0644 ${UNPACKDIR}/sentinel-heal.service ${D}${systemd_system_unitdir}/
    install -m 0644 ${UNPACKDIR}/sentinel-update-resume.service ${D}${systemd_system_unitdir}/
}

FILES:${PN} += " \
    ${libdir}/sentinel \
    ${datadir}/sentinel/fw-update-targets.json \
    ${sysconfdir}/sentinel/lifecycle.conf \
    ${systemd_system_unitdir}/sentinel-update-gate@.service \
    ${systemd_system_unitdir}/sentinel-update-attest@.service \
    ${systemd_system_unitdir}/sentinel-heal.service \
    ${systemd_system_unitdir}/sentinel-update-resume.service \
    "
RDEPENDS:${PN} += "pldm pldmtool sentinel-daemons libgpiod-tools"
