SUMMARY = "Sentinel ledger key custody: keep the signing seed sealed in a TPM"
DESCRIPTION = "sentinel-keyseal (seal/unseal/status with tpm2-tools) and, for the bench, a unit that registers QEMU's emulated TPM. The key store itself is \
inside the Coordinator (daemons/sentinel-coordinator/src/keystore.cpp). Docs: docs/adr/0046-tpm-sealed-ledger-key.md (P09)."
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/Apache-2.0;md5=89aea4e17d99a7cacdbeed46a0096b10"

FILESEXTRAPATHS:prepend := "${THISDIR}/files:"
SRC_URI = " \
    file://sentinel-keyseal \
    file://sentinel-tpm-attach \
    file://sentinel-tpm-attach.service \
    "
S = "${UNPACKDIR}"

inherit systemd
SYSTEMD_SERVICE:${PN} = "sentinel-tpm-attach.service"
SYSTEMD_AUTO_ENABLE:${PN} = "enable"

do_install() {
    install -d ${D}${bindir} ${D}${systemd_system_unitdir}
    install -m 0755 ${UNPACKDIR}/sentinel-keyseal ${D}${bindir}/sentinel-keyseal
    install -m 0755 ${UNPACKDIR}/sentinel-tpm-attach ${D}${bindir}/sentinel-tpm-attach
    install -m 0644 ${UNPACKDIR}/sentinel-tpm-attach.service ${D}${systemd_system_unitdir}/
}

FILES:${PN} += "${systemd_system_unitdir}/sentinel-tpm-attach.service"
RDEPENDS:${PN} += "tpm2-tools libtss2-tcti-device"
