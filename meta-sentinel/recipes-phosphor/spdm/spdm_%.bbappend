# Sentinel P04: the open SPDM requester chain (NVIDIA/IBM/Qualcomm/Arm changes, none merged), carried as patches, plus our
# own fixes. SENTINEL_SPDM_VARIANT selects the build:
#   fixed   (default)  chain incl. CHALLENGE (94632-94634), timeouts (95257), our bind() fix and trust-anchor provisioning
#   nobindfix          fixed minus the bind() fix (0021): proves the EADDRINUSE bug with two devices (story e10u)
#   unfixed            the chain as it stood BEFORE CHALLENGE existed, without our fixes: used only to show "bug vs fix"
# Change it in conf/local.conf (SENTINEL_SPDM_VARIANT = "unfixed") and rebuild; only this recipe and the image are rebuilt.
FILESEXTRAPATHS:prepend := "${THISDIR}/../../../patches/spdm:"
SENTINEL_SPDM_VARIANT ?= "fixed"
SENTINEL_SPDM_BASE = " \
    file://0001-93555-spdmd-make-add-report-whether-a-device-newly-added.patch \
    file://0002-80264-spdmd-add-d-bus-responder-for-spdm-devices.patch \
    file://0003-92880-spdmd-remove-all-dbus-objects-when-mctpd-disappears.patch \
    file://0004-80272-spdmd-add-d-bus-component-integrity-interface.patch \
    file://0005-80274-spdmd-add-trusted-component-d-bus-object.patch \
    file://0006-80267-spdmd-add-libspdm-dependency-and-device-secret-lib.patch \
    file://0007-80311-spdmd-add-spdmtransport-class-for-common-functions.patch \
    file://0008-80355-spdmd-add-mctp-helper-functions-for-spdm-mctp-transport.patch \
    file://0009-80358-spdmd-implement-spdm-mctp-transport-layer.patch \
    file://0010-82350-spdmd-add-test-cases-for-mctp-helper.patch \
    file://0011-81123-spdmd-implement-digest.patch \
    file://0012-83058-spdmd-implement-certificate.patch \
    file://0013-83094-spdmd-add-support-for-certificate-d-bus-object.patch \
    file://0014-84019-spdm-implement-get-signed-measurements-functionality.patch \
    file://0015-94240-spdm-fix-version-response-for-getsignedmeasurements.patch \
    file://0023-95247-spdmd-fix-libspdm-3-8-2-static-library-layout.patch \
    "
SENTINEL_SPDM_FIXES = " \
    file://0016-94632-spdmd-serialize-spdm-requester-connection-access.patch \
    file://0017-94633-spdmd-reuse-negotiated-spdm-requester-connections.patch \
    file://0018-94634-spdmd-authenticate-responders-using-get-challenge.patch \
    file://0019-95770-spdm-initialize-transport-for-vca-flow.patch \
    file://0020-95257-spdmd-respect-mctp-response-timeouts.patch \
    file://0021-sentinel-do-not-bind-mctp-request-socket.patch \
    file://0022-sentinel-provision-trust-anchors.patch \
    "
SRC_URI:append = "${SENTINEL_SPDM_BASE}"
# variant "nobindfix" = fixed, minus our bind() fix (0021): used only to prove the EADDRINUSE bug with two devices (story e10u)
SENTINEL_SPDM_FIXES_NOBIND = "${@' '.join(f for f in d.getVar('SENTINEL_SPDM_FIXES').split() if '0021-' not in f)}"
SRC_URI:append = "${@d.getVar('SENTINEL_SPDM_FIXES') if d.getVar('SENTINEL_SPDM_VARIANT') == 'fixed' else (d.getVar('SENTINEL_SPDM_FIXES_NOBIND') if d.getVar('SENTINEL_SPDM_VARIANT') == 'nobindfix' else '')}"
# always last, in both variants: makes the carried code compile against the pinned phosphor-dbus-interfaces
SRC_URI:append = " file://0024-sentinel-compile-against-pinned-pdi.patch file://0025-sentinel-set-spdm-request-rtt.patch"
# fixed only, applied last: a chain without a provisioned authority is a failure (found by story E09)
SENTINEL_SPDM_TAIL = " file://0026-sentinel-reject-unanchored-chain.patch"
SRC_URI:append = "${@d.getVar('SENTINEL_SPDM_TAIL') if d.getVar('SENTINEL_SPDM_VARIANT') in ('fixed', 'nobindfix') else ''}"
