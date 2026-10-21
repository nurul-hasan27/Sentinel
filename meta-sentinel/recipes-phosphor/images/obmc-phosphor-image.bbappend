# Sentinel: add the PLDM daemon/tool and mctpd (not in the stock evb-ast2600 image), our lane bring-up (P02),
# and (P03) the Safety Coordinator, evidence ledger and AMD CPER decoder plugin.
# Deliberately NOT changing DISTRO_FEATURES (that would rebuild nearly everything).
IMAGE_INSTALL:append = " pldm pldmtool mctpd sentinel-mctp-lanes sentinel-daemons sentinel-trust spdm sentinel-facility entity-manager dbus-sensors"

# Sentinel P06: image variants. SENTINEL_VARIANT is set in conf/local.conf by bench/build-image.sh (default | hardened); see ADR 0023.
# hardened: IPMI over LAN is not installed (the upstream switch phosphor-no-ipmi-rmcp, done at image level so no DISTRO_FEATURES change
# rebuilds everything), and root must change the factory password at first login (shadow "last change" = 0, as `passwd --expire root`).
SENTINEL_VARIANT ?= "default"
FEATURE_PACKAGES_obmc-net-ipmi = "${@'' if d.getVar('SENTINEL_VARIANT') == 'hardened' else 'phosphor-ipmi-net'}"
ROOTFS_POSTPROCESS_COMMAND += "${@'sentinel_expire_root; ' if d.getVar('SENTINEL_VARIANT') == 'hardened' else ''}"
sentinel_expire_root() {
    sed -i 's/^root:\([^:]*\):[0-9]*:/root:\1:0:/' ${IMAGE_ROOTFS}/etc/shadow
    grep -q '^root:[^:]*:0:' ${IMAGE_ROOTFS}/etc/shadow || bbfatal "sentinel_expire_root: root entry not changed"
}

# Switching between variants leaves an EMPTY activationdata/<other key type> directory in the recipe sysroot, and the stock
# get_pubkey_type() simply takes os.listdir()[0]: it then looks for a public key in the empty directory (found building the
# hardened variant, P06). Remove empty key directories first.
python sentinel_clean_stale_pubkeys() {
    import os
    base = get_pubkey_basedir(d)
    if os.path.isdir(base):
        for name in os.listdir(base):
            p = os.path.join(base, name)
            if os.path.isdir(p) and not os.listdir(p):
                os.rmdir(p)
}
do_copy_signing_pubkey[prefuncs] += "sentinel_clean_stale_pubkeys"
