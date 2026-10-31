# Sentinel: add the PLDM daemon/tool and mctpd (not in the stock evb-ast2600 image), our lane bring-up (P02),
# and (P03) the Safety Coordinator, evidence ledger and AMD CPER decoder plugin.
# Deliberately NOT changing DISTRO_FEATURES (that would rebuild nearly everything).
IMAGE_INSTALL:append = " pldm pldmtool mctpd sentinel-mctp-lanes sentinel-daemons sentinel-trust spdm sentinel-facility sentinel-lifecycle sentinel-keystore entity-manager dbus-sensors"

# Sentinel P06: image variants. SENTINEL_VARIANT is set in conf/local.conf by bench/build-image.sh (default | hardened); see ADR 0023.
# hardened: IPMI over LAN is not installed (the upstream switch phosphor-no-ipmi-rmcp, done at image level so no DISTRO_FEATURES change
# rebuilds everything), and root must change the factory password at first login (shadow "last change" = 0, as `passwd --expire root`).
SENTINEL_VARIANT ?= "default"
FEATURE_PACKAGES_obmc-net-ipmi = "${@'' if d.getVar('SENTINEL_VARIANT') == 'hardened' else 'phosphor-ipmi-net'}"
ROOTFS_POSTPROCESS_COMMAND += "${@'sentinel_expire_root; sentinel_pam_no_ipmi; ' if d.getVar('SENTINEL_VARIANT') == 'hardened' else ''}"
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

# Without IPMI-over-LAN the PAM password stack must not mention the IPMI modules: their package is gone, and "Module is unknown" makes
# EVERY password change fail (found building the hardened variant: PATCH Password -> HTTP 500). Upstream gets the same result through the
# distro feature (libpam-no-ipmi-rmcp/pam.d/common-password); here the same three edits are made on the image.
sentinel_pam_no_ipmi() {
    f=${IMAGE_ROOTFS}/etc/pam.d/common-password
    sed -i -e '/pam_ipmicheck.so/d' -e '/pam_ipmisave.so/d' -e 's/^\(password[[:space:]]*\)\[success=ok default=die\]\([[:space:]]*pam_unix.so\)/\1[success=1 default=die]\2/' $f
    grep -q 'pam_ipmi' $f && bbfatal "sentinel_pam_no_ipmi: IPMI modules still referenced"
    grep -q 'success=1 default=die\]\s*pam_unix.so' $f || bbfatal "sentinel_pam_no_ipmi: pam_unix line not adjusted"
}

# Sentinel P07: a read-only golden copy of every file in /etc/sentinel, with a manifest of fingerprints, for the self-healing service (sentinel-heal).
# Made from the final rootfs so it is exactly what was shipped; the ledger and keys live in /var/lib/sentinel and are never part of it.
ROOTFS_POSTPROCESS_COMMAND += "sentinel_golden_config; "
sentinel_golden_config() {
    G=${IMAGE_ROOTFS}/usr/share/sentinel/golden
    install -d $G
    : > $G/MANIFEST.sha256
    for f in $(cd ${IMAGE_ROOTFS} && find etc/sentinel -type f | sort); do
        install -D -m 0644 ${IMAGE_ROOTFS}/$f $G/$f
        (cd ${IMAGE_ROOTFS} && sha256sum $f) | sed 's#  #  /#' >> $G/MANIFEST.sha256
    done
    test -s $G/MANIFEST.sha256 || bbfatal "sentinel_golden_config: no files found under /etc/sentinel"
}

# P09 Stage C: lrzsz (serial file transfer) is not used by any Sentinel feature and has two open advisories (evidence/P09/vex/triage.csv).
# CHANGED BUT NOT BUILT OR VERIFIED: it only takes effect at the next image build, and only if lrzsz is listed in IMAGE_INSTALL directly.
# If another package pulls it in, it stays; check the image manifest after the next build (see docs/phases/P09-closure-polish-soak/DEVIATIONS.md item 34).
IMAGE_INSTALL:remove = " lrzsz"
