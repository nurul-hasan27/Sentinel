# Sentinel P06: the hardened variant checks firmware package signatures (meson option verify-signature, off in the stock Yocto recipe),
# trusts only our test public key (SIGNING_PUBLIC_KEY, set by bench/build-image.sh) and REFUSES a package whose signature fails
# (patch: upstream only refuses in field mode, which this image cannot enter). Default variant: unchanged. ADR 0023.
FILESEXTRAPATHS:prepend := "${THISDIR}/../../../patches/phosphor-bmc-code-mgmt:"
SRC_URI:append = "${@' file://0001-refuse-bad-signature.patch' if d.getVar('SENTINEL_VARIANT') == 'hardened' else ''}"
PACKAGECONFIG:append = "${@' verify_signature' if d.getVar('SENTINEL_VARIANT') == 'hardened' else ''}"
