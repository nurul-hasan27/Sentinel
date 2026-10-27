# Sentinel P08: mctpd 2.7 (tag v2.7, commit eca0e9a7), same recipe body as the layer's mctpd_2.6.bb with the commit pinned.
require recipes-support/mctp/mctp.inc

SUMMARY = "Management Component Transport Protocol (MCTP) control protocol daemon"

SRCREV = "eca0e9a7f87ed478be206e4f52bcd51561da18aa"

inherit systemd features_check useradd

do_install:append () {
    install -d ${D}${systemd_system_unitdir}
    install -m 0644 ${S}/conf/mctpd.service \
            ${D}${systemd_system_unitdir}/mctpd.service
    install -m 0644 ${S}/conf/*.target \
            ${D}${systemd_system_unitdir}/
    install -d ${D}${datadir}/dbus-1/system.d
    install -m 0644 ${S}/conf/mctpd-dbus.conf \
            ${D}${datadir}/dbus-1/system.d/mctpd.conf
}

SYSTEMD_SERVICE:${PN} = "mctpd.service mctp.target mctp-local.target"

USERADD_PACKAGES = "${PN}"
USERADD_PARAM:${PN} = "-r -U -s /bin/false mctpd"

DEPENDS += "systemd"
REQUIRED_DISTRO_FEATURES = "systemd"

# Meson adds mctp utility binaries to FILES and do_install(), which cannot be
# overriden by MESON_TARGET. Override FILES and remove binaries to correct.
FILES:${PN} = "${datadir}/dbus-1/system.d/mctpd.conf ${sbindir}/mctpd"

do_install:append () {
    rm -r ${D}${bindir}
}
