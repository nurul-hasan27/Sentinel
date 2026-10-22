SUMMARY = "Sentinel test trust material: provisioned trust anchor, reference values and the key that signs them"
DESCRIPTION = "TEST artifacts for the emulated bench (public data only): the DMTF libspdm sample CA as the one provisioned trust anchor, signed \
reference values for the sample accelerator, and the public halves of the provisioning key and of the release signer's key. In the 'unfixed' variant nothing is installed, \
which reproduces a BMC with no provisioned anchors (trust on first use)."
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/Apache-2.0;md5=89aea4e17d99a7cacdbeed46a0096b10"

SRC_URI = " \
    file://provisioning.pub \
    file://release.pub \
    file://approvers.json \
    file://refvals.json \
    file://refvals.d/refvals-1.1.0.json \
    file://anchors/test-dmtf-sample-ca.der \
    "
S = "${UNPACKDIR}"
SENTINEL_SPDM_VARIANT ?= "fixed"
FILES:${PN} = "${sysconfdir}/sentinel/trust"

do_install() {
    if [ "${SENTINEL_SPDM_VARIANT}" != "unfixed" ]; then
        install -d ${D}${sysconfdir}/sentinel/trust/anchors
        install -m 0644 ${UNPACKDIR}/provisioning.pub ${D}${sysconfdir}/sentinel/trust/provisioning.pub
        # P07a: public half of the release signer's key (a different key from the provisioning key); the signed release list itself is published at run time
        install -m 0644 ${UNPACKDIR}/release.pub ${D}${sysconfdir}/sentinel/trust/release.pub
        # P07a: the signed roster of people who may release a hold (public keys only; their private keys never leave the Mac)
        install -m 0644 ${UNPACKDIR}/approvers.json ${D}${sysconfdir}/sentinel/trust/approvers.json
        install -m 0644 ${UNPACKDIR}/refvals.json ${D}${sysconfdir}/sentinel/trust/refvals.json
        install -d ${D}${sysconfdir}/sentinel/trust/refvals.d
        install -m 0644 ${UNPACKDIR}/refvals.d/refvals-1.1.0.json ${D}${sysconfdir}/sentinel/trust/refvals.d/refvals-1.1.0.json
        install -m 0644 ${UNPACKDIR}/anchors/test-dmtf-sample-ca.der ${D}${sysconfdir}/sentinel/trust/anchors/
    fi
}
ALLOW_EMPTY:${PN} = "1"
